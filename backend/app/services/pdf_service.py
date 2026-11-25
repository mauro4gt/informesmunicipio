import logging
import os
import shutil
import subprocess
import uuid
from pathlib import Path

from app.core.config import settings
from app.services.docx_service import generate_docx

logger = logging.getLogger(__name__)


class PdfGenerationError(RuntimeError):
    pass


def _soffice_cmd(docx_path: str, outdir: str, profile_dir: str) -> list[str]:
    return [
        "soffice",
        "--headless",
        "--norestore",
        "--nodefault",
        "--nolockcheck",
        "--invisible",
        f"-env:UserInstallation=file://{profile_dir}",
        "--convert-to",
        "pdf",
        "--outdir",
        outdir,
        docx_path,
    ]


def generate_pdf(informe) -> str:
    """Genera PDF desde el DOCX del informe. Retorna ruta absoluta del PDF.

    Si LibreOffice falla, lanza PdfGenerationError; el DOCX debe permanecer disponible.
    """
    docs_dir = Path(settings.documents_dir)
    docs_dir.mkdir(parents=True, exist_ok=True)

    docx_path = informe.docx_path if informe.docx_path and os.path.exists(informe.docx_path) else None
    if not docx_path:
        docx_path = generate_docx(informe)

    docx_path = str(Path(docx_path).resolve())
    outdir = str(docs_dir.resolve())
    expected_pdf = docs_dir / (Path(docx_path).stem + ".pdf")

    last_err = None
    for attempt in range(2):  # 1 intento + 1 reintento
        profile_dir = f"/tmp/lo_profile_{uuid.uuid4().hex}"
        Path(profile_dir).mkdir(parents=True, exist_ok=True)
        try:
            cmd = _soffice_cmd(docx_path, outdir, profile_dir)
            logger.info("Generando PDF intento %s: %s", attempt + 1, " ".join(cmd))
            proc = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=90,
                env={**os.environ, "HOME": "/tmp"},
            )
            if proc.returncode != 0:
                last_err = f"soffice rc={proc.returncode}: {proc.stderr.strip() or proc.stdout.strip()}"
                logger.warning("Fallo conversión PDF intento %s: %s", attempt + 1, last_err)
                continue
            if expected_pdf.exists() and expected_pdf.stat().st_size > 0:
                return str(expected_pdf.resolve())
            # buscar cualquier pdf reciente con mismo stem
            candidates = sorted(docs_dir.glob(f"{Path(docx_path).stem}*.pdf"), key=lambda p: p.stat().st_mtime, reverse=True)
            if candidates and candidates[0].stat().st_size > 0:
                return str(candidates[0].resolve())
            last_err = f"soffice finalizó sin generar PDF. stdout={proc.stdout.strip()} stderr={proc.stderr.strip()}"
            logger.warning("PDF no generado intento %s: %s", attempt + 1, last_err)
        except subprocess.TimeoutExpired as e:
            last_err = f"Timeout convirtiendo DOCX a PDF tras 90s: {e}"
            logger.warning("Timeout PDF intento %s", attempt + 1)
        except Exception as e:
            last_err = f"Error inesperado en conversión PDF: {e}"
            logger.exception("Error PDF intento %s", attempt + 1)
        finally:
            shutil.rmtree(profile_dir, ignore_errors=True)

    raise PdfGenerationError(last_err or "No se pudo generar el PDF.")
