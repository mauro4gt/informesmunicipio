import logging
import os
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from app.services.document_storage import document_path, is_legacy_path
from app.services.docx_service import generate_docx

logger = logging.getLogger(__name__)


class PdfGenerationError(RuntimeError):
    pass


def _soffice_cmd(docx_path: Path, outdir: Path, profile_dir: Path) -> list[str]:
    return [
        "soffice",
        "--headless",
        "--norestore",
        "--nodefault",
        "--nolockcheck",
        "--invisible",
        f"-env:UserInstallation={profile_dir.as_uri()}",
        "--convert-to",
        "pdf",
        "--outdir",
        str(outdir),
        str(docx_path),
    ]


def generate_pdf(informe) -> str:
    """Convierte un DOCX del mismo informe y publica el PDF de forma atómica."""
    if is_legacy_path(informe.id, informe.docx_path, "docx"):
        raise PdfGenerationError("El DOCX histórico requiere revisión.")
    docx_path = document_path(informe.id, "docx")
    if not informe.docx_path or not docx_path.is_file():
        docx_path = Path(generate_docx(informe))

    target = document_path(informe.id, "pdf")
    for attempt in range(1, 3):
        try:
            with TemporaryDirectory(dir=target.parent) as directory:
                work = Path(directory)
                proc = subprocess.run(
                    _soffice_cmd(docx_path, work, work / "profile"),
                    capture_output=True,
                    text=True,
                    timeout=90,
                    env={**os.environ, "HOME": "/tmp"},
                )
                pending = work / target.name
                if proc.returncode == 0 and pending.is_file() and pending.stat().st_size:
                    os.replace(pending, target)
                    return str(target)
                logger.warning("PDF informe %s, intento %s, código %s: %s",
                               informe.id, attempt, proc.returncode, proc.stderr.strip())
        except (OSError, subprocess.TimeoutExpired):
            logger.exception("Error de conversión del informe %s, intento %s", informe.id, attempt)

    raise PdfGenerationError("LibreOffice no generó un PDF en los intentos permitidos.")
