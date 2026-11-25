import re
from datetime import date
from typing import Optional

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.contador import Contador


def _prefix() -> str:
    return settings.report_prefix or "PRD-PP"


def format_numero(anio: int, secuencial: int) -> str:
    return f"{_prefix()}-{anio}-{secuencial:04d}"


def parse_numero(numero: str) -> tuple[int, int]:
    """Valida un número escrito por el usuario y devuelve ``(anio, secuencial)``.

    Formato esperado: ``PREFIJO-AAAA-NNNN`` (por defecto ``PRD-PP-2026-0286``).
    """
    patron = re.compile(rf"^{re.escape(_prefix())}-(\d{{4}})-(\d{{4}})$")
    match = patron.match((numero or "").strip())
    if not match:
        raise ValueError(f"El número debe tener el formato {_prefix()}-AAAA-NNNN (ej. {_prefix()}-2026-0286).")
    anio, secuencial = int(match.group(1)), int(match.group(2))
    if not 2000 <= anio <= 2100:
        raise ValueError("El año del número debe estar entre 2000 y 2100.")
    if secuencial < 1:
        raise ValueError("El secuencial debe ser mayor que cero.")
    return anio, secuencial


def sincronizar_contador(db: Session, anio: int, secuencial: int) -> None:
    """Mantiene el contador al menos tan alto como el número escrito manualmente."""
    contador = ensure_counter(db, anio)
    if secuencial > contador.ultimo_numero:
        contador.ultimo_numero = secuencial
        db.flush()


def ensure_counter(db: Session, anio: int) -> Contador:
    """Obtiene (y crea si no existe) el contador del año, bloqueado para actualización.

    Seguro ante concurrencia en la creación inicial: usa INSERT ... ON CONFLICT DO NOTHING
    y luego SELECT ... FOR UPDATE.
    """
    stmt = select(Contador).where(Contador.anio == anio).with_for_update()
    contador = db.execute(stmt).scalar_one_or_none()
    if contador is not None:
        return contador

    # Inicialización: si es el año configurado, parte del último número conocido
    if anio == settings.initial_report_year:
        inicial = settings.initial_report_last_number
    else:
        inicial = 0

    insert_stmt = (
        pg_insert(Contador)
        .values(anio=anio, ultimo_numero=inicial)
        .on_conflict_do_nothing(index_elements=["anio"])
    )
    db.execute(insert_stmt)
    db.flush()

    contador = db.execute(stmt).scalar_one()
    return contador


def allocate_numero(db: Session, fecha: Optional[date] = None) -> tuple[str, int, int]:
    """Asigna el siguiente número de informe de forma transaccional.

    Debe llamarse dentro de una transacción activa; usa SELECT ... FOR UPDATE
    sobre la fila de contador del año para evitar duplicados en concurrencia.
    """
    anio = (fecha or date.today()).year
    contador = ensure_counter(db, anio)
    contador.ultimo_numero += 1
    secuencial = contador.ultimo_numero
    numero = format_numero(anio, secuencial)
    db.flush()
    return numero, anio, secuencial


def peek_next_numero(db: Session, anio: Optional[int] = None) -> str:
    """Devuelve cuál sería el próximo número (sin reservarlo)."""
    anio = anio or date.today().year
    stmt = select(Contador).where(Contador.anio == anio)
    contador = db.execute(stmt).scalar_one_or_none()
    if contador is None:
        base = settings.initial_report_last_number if anio == settings.initial_report_year else 0
        return format_numero(anio, base + 1)
    return format_numero(anio, contador.ultimo_numero + 1)


def release_numero(db: Session, informe) -> bool:
    """Libera el número de un informe anulado si era el último asignado del año.

    Se llama dentro de la misma transacción que cambia el estado a 'Anulado'.
    Retorna True cuando el contador retrocedió y el número queda disponible.
    """
    contador = ensure_counter(db, informe.anio)
    if contador.ultimo_numero == informe.secuencial:
        contador.ultimo_numero = max(0, informe.secuencial - 1)
        db.flush()
        return True
    return False
