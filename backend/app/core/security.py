import secrets
from datetime import datetime, timedelta, timezone
from typing import Any, Optional

from jose import jwt
from passlib.context import CryptContext

from app.core.config import settings

pwd_context = CryptContext(schemes=["argon2"], deprecated="auto")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)


def create_access_token(subject: str | Any, expires_delta: Optional[timedelta] = None) -> str:
    """Crea un token independiente para cada inicio de sesión.

    El ``jti`` garantiza que dos accesos del mismo usuario (incluso en el mismo
    segundo) produzcan tokens distintos, por lo que varias sesiones pueden
    permanecer abiertas sin invalidarse entre sí.
    """
    ahora = datetime.now(timezone.utc)
    if expires_delta:
        expire = ahora + expires_delta
    else:
        expire = ahora + timedelta(minutes=settings.access_token_expire_minutes)
    to_encode = {
        "sub": str(subject),
        "iat": ahora,
        "exp": expire,
        "jti": secrets.token_urlsafe(16),
    }
    encoded_jwt = jwt.encode(to_encode, settings.secret_key, algorithm=settings.jwt_algorithm)
    return encoded_jwt
