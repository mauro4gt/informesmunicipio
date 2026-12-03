from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy import desc, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user, require_admin
from app.models.adjunto import Adjunto
from app.models.componente import Componente
from app.models.compromiso import Compromiso
from app.models.contador import Contador
from app.models.firmante import Firmante
from app.models.informe import Informe
from app.models.script_bd import ScriptBD
from app.models.usuario import Usuario
from app.schemas.informe import InformeCreate, InformeListOut, InformeOut
from app.services.document_storage import is_legacy_path
from app.services.numbering import (
    allocate_numero,
    ensure_counter,
    format_numero,
    parse_numero,
    peek_next_numero,
    release_numero,
    sincronizar_contador,
)

router = APIRouter(prefix="/informes", tags=["informes"])


def _validar(payload: InformeCreate):
    if not payload.incluye_aplicativo and not payload.incluye_base_datos:
        raise HTTPException(status_code=400, detail="Debe seleccionar al menos un componente: Aplicativo o Base de Datos.")
    if payload.incluye_aplicativo and not payload.componentes:
        raise HTTPException(status_code=400, detail="Debe agregar al menos un componente aplicativo.")
    if payload.incluye_base_datos and not payload.scripts_bd:
        # permitimos scripts_bd vacíos? mejor exigir al menos fila o permitir evidencia; spec dice tabla dinámica
        pass


def _procesar_numero_manual(db: Session, payload: InformeCreate, exclude_id: int | None = None) -> tuple[str, int, int]:
    """Valida el número digitado y comprueba que no esté usado por otro informe activo."""
    try:
        anio, secuencial = parse_numero(payload.numero)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    numero = payload.numero.strip()
    stmt = select(Informe.id).where(Informe.numero == numero, Informe.estado != "Anulado")
    if exclude_id is not None:
        stmt = stmt.where(Informe.id != exclude_id)
    if db.execute(stmt).first():
        raise HTTPException(status_code=400, detail=f"Ya existe un informe activo con el número {numero}.")
    return numero, anio, secuencial


def _aplicar_hijos(db: Session, informe: Informe, payload: InformeCreate):
    informe.componentes.clear()
    informe.scripts_bd.clear()
    informe.compromisos.clear()
    informe.firmantes.clear()
    for i, c in enumerate(payload.componentes, start=1):
        informe.componentes.append(Componente(orden=i, **c.model_dump()))
    for i, s in enumerate(payload.scripts_bd, start=1):
        informe.scripts_bd.append(ScriptBD(orden=i, **s.model_dump()))
    for i, c in enumerate(payload.compromisos, start=1):
        informe.compromisos.append(Compromiso(orden=i, **c.model_dump()))
    for i, f in enumerate(payload.firmantes, start=1):
        informe.firmantes.append(Firmante(orden=i, **f.model_dump()))


class SetContadorPayload(BaseModel):
    anio: int = Field(ge=2000, le=2100)
    ultimo_numero: int = Field(ge=0, le=999999)


@router.get("/next-number")
def next_number(anio: int | None = Query(default=None), db: Session = Depends(get_db), _: Usuario = Depends(get_current_user)):
    anio = anio or date.today().year
    return {"anio": anio, "numero": peek_next_numero(db, anio)}


@router.post("/set-next-number")
def set_next_number(payload: SetContadorPayload, db: Session = Depends(get_db), _: Usuario = Depends(require_admin)):
    """Configura el contador para que el próximo número asignado sea ultimo_numero + 1.
    No permite retroceder por debajo de secuenciales ya existentes en informes del año.
    """
    max_existente = db.scalar(
        select(func.max(Informe.secuencial)).where(
            Informe.anio == payload.anio,
            Informe.estado != "Anulado",
        )
    ) or 0
    if payload.ultimo_numero < max_existente:
        raise HTTPException(
            status_code=400,
            detail=f"No se puede fijar el contador en {payload.ultimo_numero}: ya existen informes hasta el secuencial {max_existente} en {payload.anio}.",
        )
    contador = ensure_counter(db, payload.anio)
    contador.ultimo_numero = payload.ultimo_numero
    db.commit()
    return {
        "ok": True,
        "anio": payload.anio,
        "ultimo_numero": contador.ultimo_numero,
        "proximo_numero": format_numero(payload.anio, contador.ultimo_numero + 1),
    }


@router.get("", response_model=list[InformeListOut])
def listar(
    anio: int | None = Query(default=None),
    proyecto: str | None = Query(default=None),
    q: str | None = Query(default=None),
    db: Session = Depends(get_db),
    _: Usuario = Depends(get_current_user),
):
    stmt = select(Informe).order_by(desc(Informe.created_at))
    if anio:
        stmt = stmt.where(Informe.anio == anio)
    if proyecto:
        stmt = stmt.where(Informe.proyecto_nombre.ilike(f"%{proyecto}%"))
    if q:
        like = f"%{q}%"
        stmt = stmt.where((Informe.numero.ilike(like)) | (Informe.proyecto_nombre.ilike(like)))
    return db.execute(stmt).scalars().all()


@router.post("", response_model=InformeOut)
def crear(payload: InformeCreate, db: Session = Depends(get_db), user: Usuario = Depends(get_current_user)):
    _validar(payload)
    try:
        numero, anio, secuencial = _procesar_numero_manual(db, payload)
        data = payload.model_dump(exclude={"numero", "componentes", "scripts_bd", "compromisos", "firmantes"})
        informe = Informe(
            numero=numero,
            anio=anio,
            secuencial=secuencial,
            estado="Generado",
            creado_por_id=user.id,
            **data,
        )
        db.add(informe)
        db.flush()
        sincronizar_contador(db, anio, secuencial)
        _aplicar_hijos(db, informe, payload)
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Ya existe un informe activo con ese número.")
    except Exception:
        db.rollback()
        raise
    db.refresh(informe)
    return informe


@router.get("/{informe_id}", response_model=InformeOut)
def obtener(informe_id: int, db: Session = Depends(get_db), _: Usuario = Depends(get_current_user)):
    informe = db.get(Informe, informe_id)
    if not informe:
        raise HTTPException(status_code=404, detail="Informe no encontrado.")
    return informe


@router.put("/{informe_id}", response_model=InformeOut)
def actualizar(informe_id: int, payload: InformeCreate, db: Session = Depends(get_db), _: Usuario = Depends(get_current_user)):
    _validar(payload)
    informe = db.get(Informe, informe_id, with_for_update=True)
    if not informe:
        raise HTTPException(status_code=404, detail="Informe no encontrado.")
    if informe.estado == "Anulado":
        raise HTTPException(status_code=400, detail="No se puede editar un informe anulado.")
    try:
        numero, anio, secuencial = _procesar_numero_manual(db, payload, exclude_id=informe_id)
        data = payload.model_dump(exclude={"numero", "componentes", "scripts_bd", "compromisos", "firmantes"})
        for k, v in data.items():
            setattr(informe, k, v)
        informe.numero = numero
        informe.anio = anio
        informe.secuencial = secuencial
        _aplicar_hijos(db, informe, payload)
        if not is_legacy_path(informe.id, informe.docx_path, "docx"):
            informe.docx_path = None
        if not is_legacy_path(informe.id, informe.pdf_path, "pdf"):
            informe.pdf_path = None
        db.flush()
        sincronizar_contador(db, anio, secuencial)
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Ya existe un informe activo con ese número.")
    db.refresh(informe)
    return informe


@router.post("/{informe_id}/anular", response_model=InformeOut)
def anular(informe_id: int, db: Session = Depends(get_db), _: Usuario = Depends(get_current_user)):
    informe = db.get(Informe, informe_id)
    if not informe:
        raise HTTPException(status_code=404, detail="Informe no encontrado.")
    if informe.estado != "Anulado":
        informe.estado = "Anulado"
        db.flush()
        # Si era el último número asignado del año, el contador retrocede y
        # el número queda disponible para el próximo informe.
        release_numero(db, informe)
    db.commit()
    db.refresh(informe)
    return informe


@router.post("/{informe_id}/duplicar", response_model=InformeOut)
def duplicar(informe_id: int, db: Session = Depends(get_db), user: Usuario = Depends(get_current_user)):
    src = db.get(Informe, informe_id)
    if not src:
        raise HTTPException(status_code=404, detail="Informe no encontrado.")
    try:
        numero, anio, secuencial = allocate_numero(db, date.today())
        nuevo = Informe(
            numero=numero, anio=anio, secuencial=secuencial,
            tipo_intervencion=src.tipo_intervencion,
            fecha_informe=date.today(),
            numero_informe_cambios=src.numero_informe_cambios,
            proyecto_nombre=src.proyecto_nombre,
            proyecto_version=src.proyecto_version,
            fecha_despliegue_app=src.fecha_despliegue_app,
            fecha_despliegue_bd=src.fecha_despliegue_bd,
            tecnico_aseguramiento_calidad=src.tecnico_aseguramiento_calidad,
            tecnico_ing_soluciones=src.tecnico_ing_soluciones,
            tecnico_infraestructura=src.tecnico_infraestructura,
            tecnico_base_datos=src.tecnico_base_datos,
            pm_proyecto=src.pm_proyecto,
            tipo_despliegue=src.tipo_despliegue,
            fecha_para_despliegue=src.fecha_para_despliegue,
            ventana_mantenimiento=src.ventana_mantenimiento,
            duracion_estimada=src.duracion_estimada,
            componentes_despliegue=src.componentes_despliegue,
            informe_cambios_detalle=src.informe_cambios_detalle,
            path_repositorio=src.path_repositorio,
            antecedente=src.antecedente,
            incluye_aplicativo=src.incluye_aplicativo,
            incluye_base_datos=src.incluye_base_datos,
            resultado_final=src.resultado_final,
            notas_complementarias=src.notas_complementarias,
            estado="Generado",
            creado_por_id=user.id,
        )
        db.add(nuevo)
        db.flush()
        for c in src.componentes:
            nuevo.componentes.append(Componente(orden=c.orden, componente=c.componente, descripcion=c.descripcion, urls=c.urls, observaciones=c.observaciones))
        for s in src.scripts_bd:
            nuevo.scripts_bd.append(ScriptBD(orden=s.orden, motor_bd=s.motor_bd, nombre_bd=s.nombre_bd, script_nombre=s.script_nombre, ruta_script=s.ruta_script, descripcion=s.descripcion, observaciones=s.observaciones))
        for c in src.compromisos:
            nuevo.compromisos.append(Compromiso(orden=c.orden, descripcion=c.descripcion, responsable=c.responsable, fecha_maxima=c.fecha_maxima))
        for f in src.firmantes:
            nuevo.firmantes.append(Firmante(orden=f.orden, nombre=f.nombre, cargo=f.cargo))
        db.commit()
    except Exception:
        db.rollback()
        raise
    db.refresh(nuevo)
    return nuevo
