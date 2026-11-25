from sqlalchemy import Integer, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Contador(Base):
    __tablename__ = "contadores"
    __table_args__ = (UniqueConstraint("anio", name="uq_contadores_anio"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    anio: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    ultimo_numero: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
