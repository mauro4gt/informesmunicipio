from sqlalchemy import ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Componente(Base):
    __tablename__ = "componentes"

    id: Mapped[int] = mapped_column(primary_key=True)
    informe_id: Mapped[int] = mapped_column(ForeignKey("informes.id", ondelete="CASCADE"), nullable=False, index=True)
    orden: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    componente: Mapped[str] = mapped_column(String(300), nullable=False)
    descripcion: Mapped[str | None] = mapped_column(String(300), nullable=True)  # Intranet/Internet/Intranet-Internet
    urls: Mapped[str | None] = mapped_column(Text, nullable=True)  # una o varias, separadas por salto de línea
    observaciones: Mapped[str | None] = mapped_column(Text, nullable=True)

    informe = relationship("Informe", back_populates="componentes")
