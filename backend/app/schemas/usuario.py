from datetime import datetime
from pydantic import BaseModel, Field


class UsuarioBase(BaseModel):
    username: str = Field(min_length=3, max_length=100)
    nombre_completo: str = Field(min_length=1, max_length=200)
    rol: str = Field(pattern="^(Administrador|Tecnico)$")
    activo: bool = True


class UsuarioCreate(UsuarioBase):
    password: str = Field(min_length=6, max_length=128)


class UsuarioUpdate(BaseModel):
    nombre_completo: str | None = Field(default=None, min_length=1, max_length=200)
    rol: str | None = Field(default=None, pattern="^(Administrador|Tecnico)$")
    activo: bool | None = None
    password: str | None = Field(default=None, min_length=6, max_length=128)


class UsuarioOut(UsuarioBase):
    id: int
    created_at: datetime

    model_config = {"from_attributes": True}
