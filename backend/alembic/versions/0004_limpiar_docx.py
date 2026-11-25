"""Regenerar documentos sin el bloque 'Datos de la solicitud'.

Revision ID: 0004_limpiar_docx
Revises: 0003_evidencia_bd_descripcion
Create Date: 2026-11-24
"""

from typing import Union

from alembic import op


revision: str = "0004_limpiar_docx"
down_revision: Union[str, None] = "0003_evidencia_bd_descripcion"
branch_labels: Union[str, None] = None
depends_on: Union[str, None] = None


def upgrade() -> None:
    # Se limpian las rutas para que la próxima descarga regenere DOCX/PDF con el formato actual.
    op.execute("UPDATE informes SET docx_path = NULL, pdf_path = NULL")


def downgrade() -> None:
    # No es reversible: los archivos anteriores quedan sin referencia en la BD.
    pass
