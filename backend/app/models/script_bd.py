from sqlalchemy import ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class ScriptBD(Base):
    __tablename__ = "scripts_bd"

    id: Mapped[int] = mapped_column(primary_key=True)
    informe_id: Mapped[int] = mapped_column(ForeignKey("informes.id", ondelete="CASCADE"), nullable=False, index=True)
    orden: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    motor_bd: Mapped[str | None] = mapped_column(String(100), nullable=True)
    nombre_bd: Mapped[str | None] = mapped_column(String(200), nullable=True)
    script_nombre: Mapped[str | None] = mapped_column(String(300), nullable=True)  # nombre de archivo .sql
    ruta_script: Mapped[str | None] = mapped_column(String(500), nullable=True)
    descripcion: Mapped[str | None] = mapped_column(Text, nullable=True)
    observaciones: Mapped[str | None] = mapped_column(Text, nullable=True)

    informe = relationship("Informe", back_populates="scripts_bd")
