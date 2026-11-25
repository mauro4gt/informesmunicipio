"""Permitir reutilizar el número de un informe anulado.

Revision ID: 0002_release_numero_al_anular
Revises: 0001_initial_schema
Create Date: 2026-11-24
"""

from typing import Union

from alembic import op


revision: str = "0002_release_numero_al_anular"
down_revision: Union[str, None] = "0001_initial_schema"
branch_labels: Union[str, None] = None
depends_on: Union[str, None] = None


def upgrade() -> None:
    # La unicidad global se reemplaza por unicidad solo entre informes activos.
    op.drop_index("ix_informes_numero", table_name="informes")
    op.create_index("ix_informes_numero", "informes", ["numero"], unique=False)
    op.execute(
        "CREATE UNIQUE INDEX uq_informes_numero_activo "
        "ON informes (numero) WHERE estado <> 'Anulado'"
    )


def downgrade() -> None:
    op.execute("DROP INDEX IF EXISTS uq_informes_numero_activo")
    op.drop_index("ix_informes_numero", table_name="informes")
    op.create_index("ix_informes_numero", "informes", ["numero"], unique=True)
