import os
import re
from pathlib import Path
from tempfile import TemporaryDirectory

from app.core.config import settings


def document_path(informe_id: int, extension: str) -> Path:
    if informe_id is None or informe_id < 1 or extension not in {"docx", "pdf"}:
        raise ValueError("Identificador o formato de informe inválido.")
    root = Path(settings.documents_dir).resolve()
    directory = root / "informes" / str(informe_id)
    path = directory / f"informe.{extension}"
    if path.resolve() != path:
        raise ValueError("Ruta de almacenamiento de informe inválida.")
    return path


def is_legacy_path(informe_id: int, path: str | None, extension: str) -> bool:
    if not path:
        return False
    return Path(path) != document_path(informe_id, extension)


def download_name(informe, extension: str) -> str:
    project = "".join(
        ch for ch in (informe.proyecto_nombre or "") if ch.isalnum() or ch in "-_"
    ).strip("_") or "PROYECTO"
    number = re.sub(r"[^\w-]", "_", informe.numero)
    return f"{number}_{project}.{extension}"


def save_docx(document, informe_id: int) -> str:
    target = document_path(informe_id, "docx")
    target.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=target.parent) as directory:
        pending = Path(directory) / target.name
        document.save(str(pending))
        os.replace(pending, target)
    return str(target)
