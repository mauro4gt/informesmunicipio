import os
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.informe import Informe
from app.models.usuario import Usuario
from app.services.docx_service import generate_docx
from app.services.pdf_service import PdfGenerationError, generate_pdf

router = APIRouter(prefix="/informes", tags=["descargas"])


@router.post("/{informe_id}/generar-docx")
def generar_docx(informe_id: int, db: Session = Depends(get_db), _: Usuario = Depends(get_current_user)):
    informe = db.get(Informe, informe_id)
    if not informe:
        raise HTTPException(status_code=404, detail="Informe no encontrado.")
    try:
        path = generate_docx(informe)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generando DOCX: {e}")
    informe.docx_path = path
    db.commit()
    return {"ok": True, "docx_path": path, "numero": informe.numero}


@router.get("/{informe_id}/descargar-docx")
def descargar_docx(informe_id: int, db: Session = Depends(get_db), _: Usuario = Depends(get_current_user)):
    informe = db.get(Informe, informe_id)
    if not informe:
        raise HTTPException(status_code=404, detail="Informe no encontrado.")
    if not informe.docx_path or not os.path.exists(informe.docx_path):
        # generar on-demand
        path = generate_docx(informe)
        informe.docx_path = path
        db.commit()
    path = informe.docx_path
    filename = os.path.basename(path)
    return FileResponse(path, media_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document', filename=filename)


@router.post("/{informe_id}/generar-pdf")
def generar_pdf_endpoint(informe_id: int, db: Session = Depends(get_db), _: Usuario = Depends(get_current_user)):
    informe = db.get(Informe, informe_id)
    if not informe:
        raise HTTPException(status_code=404, detail="Informe no encontrado.")
    # asegurar docx
    if not informe.docx_path or not os.path.exists(informe.docx_path):
        try:
            informe.docx_path = generate_docx(informe)
            db.commit()
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Error generando DOCX previo al PDF: {e}")
    try:
        pdf_path = generate_pdf(informe)
    except PdfGenerationError as e:
        # DOCX queda disponible
        raise HTTPException(status_code=500, detail=f"No se pudo generar el PDF. El DOCX está disponible. Detalle: {e}")
    informe.pdf_path = pdf_path
    db.commit()
    return {"ok": True, "pdf_path": pdf_path, "docx_path": informe.docx_path, "numero": informe.numero}


@router.get("/{informe_id}/descargar-pdf")
def descargar_pdf(informe_id: int, db: Session = Depends(get_db), _: Usuario = Depends(get_current_user)):
    informe = db.get(Informe, informe_id)
    if not informe:
        raise HTTPException(status_code=404, detail="Informe no encontrado.")
    if not informe.docx_path or not os.path.exists(informe.docx_path):
        informe.docx_path = generate_docx(informe)
        db.commit()
    if not informe.pdf_path or not os.path.exists(informe.pdf_path):
        try:
            informe.pdf_path = generate_pdf(informe)
            db.commit()
        except PdfGenerationError as e:
            raise HTTPException(status_code=500, detail=f"No se pudo generar el PDF. El DOCX está disponible. Detalle: {e}")
    path = informe.pdf_path
    filename = os.path.basename(path)
    return FileResponse(path, media_type='application/pdf', filename=filename)
