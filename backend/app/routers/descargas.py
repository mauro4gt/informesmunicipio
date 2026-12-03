import logging
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.informe import Informe
from app.models.usuario import Usuario
from app.services.document_storage import download_name, is_legacy_path
from app.services.docx_service import generate_docx
from app.services.pdf_service import PdfGenerationError, generate_pdf

router = APIRouter(prefix="/informes", tags=["descargas"])
logger = logging.getLogger(__name__)
DOCX_MEDIA_TYPE = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"


def _obtener_informe(db: Session, informe_id: int) -> Informe:
    informe = db.get(Informe, informe_id, with_for_update=True)
    if not informe:
        raise HTTPException(status_code=404, detail="Informe no encontrado.")
    return informe


def _verificar_ruta(informe: Informe, extension: str) -> None:
    path = getattr(informe, f"{extension}_path")
    if is_legacy_path(informe.id, path, extension):
        raise HTTPException(
            status_code=409,
            detail=f"El {extension.upper()} histórico del informe {informe.id} requiere revisión. "
                   "Solicite a Operaciones verificar los respaldos.",
        )


def _guardar_docx(informe: Informe) -> None:
    try:
        informe.docx_path = generate_docx(informe)
    except Exception:
        logger.exception("Error generando DOCX del informe %s", informe.id)
        raise HTTPException(status_code=500, detail="No se pudo generar el DOCX.")


def _guardar_pdf(informe: Informe, db: Session) -> None:
    _verificar_ruta(informe, "docx")
    if not informe.docx_path or not Path(informe.docx_path).is_file():
        _guardar_docx(informe)
    try:
        informe.pdf_path = generate_pdf(informe)
    except PdfGenerationError:
        db.commit()  # Conserva el DOCX si se generó antes de intentar la conversión.
        raise HTTPException(
            status_code=500, detail="No se pudo generar el PDF. El DOCX está disponible."
        )


@router.post("/{informe_id}/generar-docx")
def generar_docx(informe_id: int, db: Session = Depends(get_db), _: Usuario = Depends(get_current_user)):
    informe = _obtener_informe(db, informe_id)
    _verificar_ruta(informe, "docx")
    _guardar_docx(informe)
    result = {"ok": True, "docx_path": informe.docx_path, "numero": informe.numero}
    db.commit()
    return result


@router.get("/{informe_id}/descargar-docx")
def descargar_docx(informe_id: int, db: Session = Depends(get_db), _: Usuario = Depends(get_current_user)):
    informe = _obtener_informe(db, informe_id)
    _verificar_ruta(informe, "docx")
    filename = download_name(informe, "docx")
    path = informe.docx_path
    if not path or not Path(path).is_file():
        _guardar_docx(informe)
        path = informe.docx_path
        db.commit()
    return FileResponse(path, media_type=DOCX_MEDIA_TYPE, filename=filename)


@router.post("/{informe_id}/generar-pdf")
def generar_pdf_endpoint(informe_id: int, db: Session = Depends(get_db), _: Usuario = Depends(get_current_user)):
    informe = _obtener_informe(db, informe_id)
    _verificar_ruta(informe, "pdf")
    _guardar_pdf(informe, db)
    result = {
        "ok": True, "pdf_path": informe.pdf_path,
        "docx_path": informe.docx_path, "numero": informe.numero,
    }
    db.commit()
    return result


@router.get("/{informe_id}/descargar-pdf")
def descargar_pdf(informe_id: int, db: Session = Depends(get_db), _: Usuario = Depends(get_current_user)):
    informe = _obtener_informe(db, informe_id)
    _verificar_ruta(informe, "pdf")
    filename = download_name(informe, "pdf")
    path = informe.pdf_path
    if not path or not Path(path).is_file():
        _guardar_pdf(informe, db)
        path = informe.pdf_path
        db.commit()
    return FileResponse(path, media_type="application/pdf", filename=filename)
