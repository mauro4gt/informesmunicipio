from datetime import date, datetime

from sqlalchemy import Boolean, Date, DateTime, ForeignKey, Index, Integer, String, Text, func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Informe(Base):
    __tablename__ = "informes"
    __table_args__ = (
        Index(
            "uq_informes_numero_activo",
            "numero",
            unique=True,
            postgresql_where=text("estado <> 'Anulado'"),
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    numero: Mapped[str] = mapped_column(String(30), nullable=False, index=True)
    anio: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    secuencial: Mapped[int] = mapped_column(Integer, nullable=False)

    tipo_intervencion: Mapped[str] = mapped_column(String(20), nullable=False)  # Requerimiento | Incidente
    fecha_informe: Mapped[date] = mapped_column(Date, nullable=False)
    numero_informe_cambios: Mapped[str | None] = mapped_column(String(150), nullable=True)

    proyecto_nombre: Mapped[str] = mapped_column(String(200), nullable=False)
    proyecto_version: Mapped[str | None] = mapped_column(String(100), nullable=True)
    fecha_despliegue_app: Mapped[date | None] = mapped_column(Date, nullable=True)
    fecha_despliegue_bd: Mapped[date | None] = mapped_column(Date, nullable=True)

    # Técnicos/roles (texto; varios nombres separados por coma o N/A)
    tecnico_aseguramiento_calidad: Mapped[str | None] = mapped_column(String(300), nullable=True)
    tecnico_ing_soluciones: Mapped[str | None] = mapped_column(String(300), nullable=True)
    tecnico_infraestructura: Mapped[str | None] = mapped_column(String(300), nullable=True)
    tecnico_base_datos: Mapped[str | None] = mapped_column(String(300), nullable=True)
    pm_proyecto: Mapped[str | None] = mapped_column(String(300), nullable=True)

    # Datos de la solicitud (opcionales)
    tipo_despliegue: Mapped[str | None] = mapped_column(String(20), nullable=True)  # Programado | Emergente
    fecha_para_despliegue: Mapped[date | None] = mapped_column(Date, nullable=True)
    ventana_mantenimiento: Mapped[str | None] = mapped_column(String(50), nullable=True)  # SI/NO + hora
    duracion_estimada: Mapped[str | None] = mapped_column(String(100), nullable=True)
    componentes_despliegue: Mapped[str | None] = mapped_column(String(50), nullable=True)  # APP/BDD/TODO
    informe_cambios_detalle: Mapped[str | None] = mapped_column(String(200), nullable=True)
    path_repositorio: Mapped[str | None] = mapped_column(String(500), nullable=True)

    antecedente: Mapped[str | None] = mapped_column(Text, nullable=True)
    evidencia_bd_descripcion: Mapped[str | None] = mapped_column(Text, nullable=True)

    incluye_aplicativo: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    incluye_base_datos: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    resultado_final: Mapped[str] = mapped_column(String(60), nullable=False)  # LIBERADO... / NO LIBERADO...
    notas_complementarias: Mapped[str | None] = mapped_column(Text, nullable=True)

    estado: Mapped[str] = mapped_column(String(20), nullable=False, default="Generado")  # Generado | Anulado
    docx_path: Mapped[str | None] = mapped_column(String(500), nullable=True)
    pdf_path: Mapped[str | None] = mapped_column(String(500), nullable=True)

    creado_por_id: Mapped[int | None] = mapped_column(ForeignKey("usuarios.id"), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    componentes = relationship("Componente", back_populates="informe", cascade="all, delete-orphan")
    scripts_bd = relationship("ScriptBD", back_populates="informe", cascade="all, delete-orphan")
    compromisos = relationship("Compromiso", back_populates="informe", cascade="all, delete-orphan")
    firmantes = relationship("Firmante", back_populates="informe", cascade="all, delete-orphan")
    adjuntos = relationship("Adjunto", back_populates="informe", cascade="all, delete-orphan")
