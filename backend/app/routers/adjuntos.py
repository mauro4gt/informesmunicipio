import os
import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.adjunto import Adjunto
from app.models.informe import Informe
from app.models.usuario import Usuario

router = APIRouter(prefix="/informes", tags=["adjuntos"])
ALLOWED = {'.png', '.jpg', '.jpeg'}
MAX_SIZE = 10 * 1024 * 1024


@router.post("/{informe_id}/adjuntos")
async def subir_adjunto(
    informe_id: int,
    tipo: str = Form(...),
    descripcion: str = Form(''),
    orden: int = Form(1),
    archivo: UploadFile = File(...),
    db: Session = Depends(get_db),
    _: Usuario = Depends(get_current_user),
):
    informe = db.get(Informe, informe_id)
    if not informe:
        raise HTTPException(status_code=404, detail="Informe no encontrado.")
    if tipo not in {'antecedente', 'evidencia_bd'}:
        raise HTTPException(status_code=400, detail="Tipo de adjunto inválido.")
    ext = Path(archivo.filename or '').suffix.lower()
    if ext not in ALLOWED:
        raise HTTPException(status_code=400, detail="Solo se permiten imágenes PNG/JPG.")
    content = await archivo.read()
    if len(content) > MAX_SIZE:
        raise HTTPException(status_code=400, detail="La imagen excede el tamaño máximo de 10 MB.")
    base = Path(settings.documents_dir) / 'adjuntos' / str(informe_id)
    base.mkdir(parents=True, exist_ok=True)
    name = f"{uuid.uuid4().hex}{ext}"
    path = base / name
    path.write_bytes(content)
    adj = Adjunto(informe_id=informe_id, tipo=tipo, nombre_archivo=archivo.filename or name, ruta_archivo=str(path), orden=orden, descripcion=descripcion or None)
    db.add(adj)
    db.commit()
    db.refresh(adj)
    return {"id": adj.id, "tipo": adj.tipo, "nombre_archivo": adj.nombre_archivo, "ruta_archivo": adj.ruta_archivo, "orden": adj.orden}


@router.get("/{informe_id}/adjuntos")
def listar_adjuntos(informe_id: int, db: Session = Depends(get_db), _: Usuario = Depends(get_current_user)):
    informe = db.get(Informe, informe_id)
    if not informe:
        raise HTTPException(status_code=404, detail="Informe no encontrado.")
    return [{"id": a.id, "tipo": a.tipo, "nombre_archivo": a.nombre_archivo, "orden": a.orden, "descripcion": a.descripcion} for a in sorted(informe.adjuntos, key=lambda x: (x.tipo, x.orden, x.id))]


@router.delete("/{informe_id}/adjuntos/{adjunto_id}")
def eliminar_adjunto(
    informe_id: int,
    adjunto_id: int,
    db: Session = Depends(get_db),
    _: Usuario = Depends(get_current_user),
):
    """Elimina una imagen adjunta (antecedente o evidencia_bd) y su archivo."""
    informe = db.get(Informe, informe_id)
    if not informe:
        raise HTTPException(status_code=404, detail="Informe no encontrado.")
    adj = db.get(Adjunto, adjunto_id)
    if not adj or adj.informe_id != informe_id:
        raise HTTPException(status_code=404, detail="Adjunto no encontrado.")

    ruta = Path(adj.ruta_archivo)
    db.delete(adj)
    db.commit()

    # Solo borrar archivos dentro del directorio configurado de documentos.
    base = Path(settings.documents_dir).resolve()
    try:
        if ruta.is_file() and base in ruta.resolve().parents:
            ruta.unlink()
    except OSError:
        pass

    return {"ok": True, "id": adjunto_id}
