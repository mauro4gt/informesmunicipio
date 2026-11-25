from pydantic import BaseModel, Field


class PersonaIn(BaseModel):
    nombre: str = Field(min_length=1, max_length=200)
    cargo: str | None = Field(default=None, max_length=200)
    activo: bool = True


class PersonaOut(PersonaIn):
    id: int
    model_config = {"from_attributes": True}


class ProyectoIn(BaseModel):
    nombre: str = Field(min_length=1, max_length=200)
    activo: bool = True


class ProyectoOut(ProyectoIn):
    id: int
    model_config = {"from_attributes": True}
