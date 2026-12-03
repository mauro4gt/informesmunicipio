"""Separar documentos históricos por ID de informe.

Revision ID: 0005_documentos_por_informe
Revises: 0004_limpiar_docx
"""

import filecmp
import logging
import os
import shutil
from collections import defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory

import sqlalchemy as sa
from alembic import context, op

from app.core.config import settings

revision = "0005_documentos_por_informe"
down_revision = "0004_limpiar_docx"
branch_labels = None
depends_on = None

logger = logging.getLogger(__name__)
informes = sa.table(
    "informes",
    sa.column("id", sa.Integer),
    sa.column("numero", sa.String),
    sa.column("proyecto_nombre", sa.String),
    sa.column("docx_path", sa.String),
    sa.column("pdf_path", sa.String),
)


def _legacy_stem(informe) -> str:
    project = "".join(
        ch for ch in (informe.proyecto_nombre or "PROYECTO") if ch.isalnum() or ch in "-_"
    ).strip("_") or "PROYECTO"
    return f"{informe.numero}_{project}"


def _copy_unless_present(source: Path, target: Path) -> bool:
    if target.exists():
        return target.is_file() and filecmp.cmp(source, target, shallow=False)
    target.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=target.parent) as staging:
        pending = Path(staging) / target.name
        shutil.copyfile(source, pending)
        try:
            os.link(pending, target)
        except FileExistsError:
            return target.is_file() and filecmp.cmp(source, target, shallow=False)
    return True


def migrate_documents(connection, root: Path) -> None:
    root = root.resolve()
    rows = connection.execute(sa.select(informes).order_by(informes.c.id)).mappings().all()
    path_owners = defaultdict(set)
    for row in rows:
        for extension in ("docx", "pdf"):
            # Incluye informes cuyas rutas anteriores se limpiaron al editar o migrar.
            path_owners[root / f"{_legacy_stem(row)}.{extension}"].add(row.id)
            path = row[f"{extension}_path"]
            if path:
                path_owners[Path(path).resolve()].add(row.id)

    for row in rows:
        for extension in ("docx", "pdf"):
            field = f"{extension}_path"
            if not row[field]:
                continue
            source = Path(row[field])
            target = root / "informes" / str(row.id) / f"informe.{extension}"
            if source == target:
                continue
            resolved = source.resolve()
            if len(path_owners[resolved]) > 1:
                reason = "ruta compartida o nombre reutilizado"
            elif source != resolved or resolved.parent != root or resolved.suffix != f".{extension}":
                reason = "ruta fuera de la ubicación histórica esperada"
            elif not resolved.is_file():
                reason = "archivo histórico ausente"
            elif target.resolve() != target or not _copy_unless_present(resolved, target):
                reason = "destino en conflicto"
            else:
                connection.execute(informes.update().where(informes.c.id == row.id).values({field: str(target)}))
                continue
            logger.warning("Revisión de respaldo pendiente: informe %s, %s, %s", row.id, extension, reason)


def upgrade() -> None:
    if context.is_offline_mode():
        raise RuntimeError("Esta migración requiere acceso a la base y al volumen de documentos.")
    connection = op.get_bind()
    connection.execute(sa.text("LOCK TABLE informes IN SHARE ROW EXCLUSIVE MODE"))
    migrate_documents(connection, Path(settings.documents_dir))


def downgrade() -> None:
    # Las rutas por ID siguen siendo válidas para descargar. Aplanarlas perdería su unicidad.
    pass
