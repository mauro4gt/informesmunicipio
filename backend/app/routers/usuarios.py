from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import require_admin
from app.core.security import get_password_hash
from app.models.usuario import Usuario
from app.schemas.usuario import UsuarioCreate, UsuarioOut, UsuarioUpdate

router = APIRouter(prefix="/usuarios", tags=["usuarios"], dependencies=[Depends(require_admin)])


@router.get("", response_model=list[UsuarioOut])
def listar(db: Session = Depends(get_db)):
    return db.execute(select(Usuario).order_by(Usuario.id)).scalars().all()


@router.post("", response_model=UsuarioOut)
def crear(payload: UsuarioCreate, db: Session = Depends(get_db)):
    if db.execute(select(Usuario).where(Usuario.username == payload.username)).scalar_one_or_none():
        raise HTTPException(status_code=400, detail="El nombre de usuario ya existe.")
    user = Usuario(
        username=payload.username,
        nombre_completo=payload.nombre_completo,
        rol=payload.rol,
        activo=payload.activo,
        password_hash=get_password_hash(payload.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@router.put("/{usuario_id}", response_model=UsuarioOut)
def actualizar(usuario_id: int, payload: UsuarioUpdate, db: Session = Depends(get_db)):
    user = db.get(Usuario, usuario_id)
    if not user:
        raise HTTPException(status_code=404, detail="Usuario no encontrado.")
    if payload.nombre_completo is not None:
        user.nombre_completo = payload.nombre_completo
    if payload.rol is not None:
        user.rol = payload.rol
    if payload.activo is not None:
        user.activo = payload.activo
    if payload.password:
        user.password_hash = get_password_hash(payload.password)
    db.commit()
    db.refresh(user)
    return user
