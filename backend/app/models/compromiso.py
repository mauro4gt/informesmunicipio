from sqlalchemy import Date, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Compromiso(Base):
    __tablename__ = "compromisos"

    id: Mapped[int] = mapped_column(primary_key=True)
    informe_id: Mapped[int] = mapped_column(ForeignKey("informes.id", ondelete="CASCADE"), nullable=False, index=True)
    orden: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    descripcion: Mapped[str] = mapped_column(Text, nullable=False)
    responsable: Mapped[str | None] = mapped_column(String(200), nullable=True)
    fecha_maxima: Mapped[str | None] = mapped_column(String(50), nullable=True)  # texto o fecha formateada

    informe = relationship("Informe", back_populates="compromisos")
