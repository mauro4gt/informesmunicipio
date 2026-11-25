from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.core.deps import get_current_user
from app.core.security import create_access_token, verify_password
from app.models.usuario import Usuario
from app.schemas.auth import Token

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=Token)
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.execute(select(Usuario).where(Usuario.username == form.username)).scalar_one_or_none()
    if not user or not verify_password(form.password, user.password_hash) or not user.activo:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Usuario o contraseña incorrectos.")
    token = create_access_token(
        subject=user.username,
        expires_delta=timedelta(minutes=settings.access_token_expire_minutes),
    )
    return Token(access_token=token, username=user.username, rol=user.rol, nombre_completo=user.nombre_completo)


@router.get("/me", response_model=Token)
def me(user: Usuario = Depends(get_current_user)):
    # token no se reemite; se devuelve info de sesión para el frontend
    return Token(access_token="", username=user.username, rol=user.rol, nombre_completo=user.nombre_completo)
