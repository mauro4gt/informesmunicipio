from datetime import date, datetime
from pydantic import BaseModel, Field


class ComponenteIn(BaseModel):
    componente: str = Field(min_length=1, max_length=300)
    descripcion: str | None = None
    urls: str | None = None
    observaciones: str | None = "Componente publicado en producción"


class ScriptBDIn(BaseModel):
    motor_bd: str | None = None
    nombre_bd: str | None = None
    script_nombre: str | None = None
    ruta_script: str | None = None
    descripcion: str | None = None
    observaciones: str | None = None


class CompromisoIn(BaseModel):
    descripcion: str = Field(min_length=1)
    responsable: str | None = None
    fecha_maxima: str | None = None


class FirmanteIn(BaseModel):
    nombre: str = Field(min_length=1, max_length=200)
    cargo: str = Field(min_length=1, max_length=200)


class InformeBase(BaseModel):
    tipo_intervencion: str = Field(pattern="^(Requerimiento|Incidente)$")
    fecha_informe: date
    numero_informe_cambios: str | None = None

    proyecto_nombre: str = Field(min_length=1, max_length=200)
    proyecto_version: str | None = None
    fecha_despliegue_app: date | None = None
    fecha_despliegue_bd: date | None = None

    tecnico_aseguramiento_calidad: str | None = None
    tecnico_ing_soluciones: str | None = None
    tecnico_infraestructura: str | None = None
    tecnico_base_datos: str | None = None
    pm_proyecto: str | None = None

    tipo_despliegue: str | None = None
    fecha_para_despliegue: date | None = None
    ventana_mantenimiento: str | None = None
    duracion_estimada: str | None = None
    componentes_despliegue: str | None = None
    informe_cambios_detalle: str | None = None
    path_repositorio: str | None = None

    antecedente: str | None = None
    evidencia_bd_descripcion: str | None = None
    incluye_aplicativo: bool = False
    incluye_base_datos: bool = False
    resultado_final: str = Field(pattern="^(LIBERADO EN PRODUCCIÓN|NO LIBERADO EN PRODUCCIÓN)$")
    notas_complementarias: str | None = None

    componentes: list[ComponenteIn] = []
    scripts_bd: list[ScriptBDIn] = []
    compromisos: list[CompromisoIn] = []
    firmantes: list[FirmanteIn] = []


class InformeCreate(InformeBase):
    # El número lo escribe el usuario; el backend valida el formato y la unicidad.
    numero: str = Field(min_length=1, max_length=30)


class InformeListOut(BaseModel):
    id: int
    numero: str
    proyecto_nombre: str
    fecha_informe: date
    tipo_intervencion: str
    resultado_final: str
    estado: str
    created_at: datetime

    model_config = {"from_attributes": True}


class InformeOut(InformeBase):
    id: int
    numero: str
    anio: int
    secuencial: int
    estado: str
    docx_path: str | None = None
    pdf_path: str | None = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
