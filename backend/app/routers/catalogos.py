from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user, require_admin
from app.models.persona import Persona
from app.models.proyecto import Proyecto
from app.schemas.catalogo import PersonaIn, PersonaOut, ProyectoIn, ProyectoOut

router = APIRouter(prefix="/catalogos", tags=["catalogos"])


@router.get("/personas", response_model=list[PersonaOut])
def listar_personas(db: Session = Depends(get_db), _: object = Depends(get_current_user)):
    return db.execute(select(Persona).order_by(Persona.nombre)).scalars().all()


@router.post("/personas", response_model=PersonaOut, dependencies=[Depends(require_admin)])
def crear_persona(payload: PersonaIn, db: Session = Depends(get_db)):
    obj = Persona(**payload.model_dump())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@router.put("/personas/{item_id}", response_model=PersonaOut, dependencies=[Depends(require_admin)])
def actualizar_persona(item_id: int, payload: PersonaIn, db: Session = Depends(get_db)):
    obj = db.get(Persona, item_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Persona no encontrada.")
    for k, v in payload.model_dump().items():
        setattr(obj, k, v)
    db.commit()
    db.refresh(obj)
    return obj


@router.delete("/personas/{item_id}", dependencies=[Depends(require_admin)])
def eliminar_persona(item_id: int, db: Session = Depends(get_db)):
    obj = db.get(Persona, item_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Persona no encontrada.")
    db.delete(obj)
    db.commit()
    return {"ok": True}


@router.get("/proyectos", response_model=list[ProyectoOut])
def listar_proyectos(db: Session = Depends(get_db), _: object = Depends(get_current_user)):
    return db.execute(select(Proyecto).order_by(Proyecto.nombre)).scalars().all()


@router.post("/proyectos", response_model=ProyectoOut, dependencies=[Depends(require_admin)])
def crear_proyecto(payload: ProyectoIn, db: Session = Depends(get_db)):
    if db.execute(select(Proyecto).where(Proyecto.nombre == payload.nombre)).scalar_one_or_none():
        raise HTTPException(status_code=400, detail="El proyecto ya existe.")
    obj = Proyecto(**payload.model_dump())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@router.put("/proyectos/{item_id}", response_model=ProyectoOut, dependencies=[Depends(require_admin)])
def actualizar_proyecto(item_id: int, payload: ProyectoIn, db: Session = Depends(get_db)):
    obj = db.get(Proyecto, item_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Proyecto no encontrado.")
    for k, v in payload.model_dump().items():
        setattr(obj, k, v)
    db.commit()
    db.refresh(obj)
    return obj


@router.delete("/proyectos/{item_id}", dependencies=[Depends(require_admin)])
def eliminar_proyecto(item_id: int, db: Session = Depends(get_db)):
    obj = db.get(Proyecto, item_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Proyecto no encontrado.")
    db.delete(obj)
    db.commit()
    return {"ok": True}
