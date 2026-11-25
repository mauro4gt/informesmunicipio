"""Agregar descripción/resumen de evidencias de base de datos.

Revision ID: 0003_evidencia_bd_descripcion
Revises: 0002_release_numero_al_anular
Create Date: 2026-11-24
"""

from typing import Union

import sqlalchemy as sa
from alembic import op


revision: str = "0003_evidencia_bd_descripcion"
down_revision: Union[str, None] = "0002_release_numero_al_anular"
branch_labels: Union[str, None] = None
depends_on: Union[str, None] = None


def upgrade() -> None:
    op.add_column(
        "informes",
        sa.Column("evidencia_bd_descripcion", sa.Text(), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("informes", "evidencia_bd_descripcion")
