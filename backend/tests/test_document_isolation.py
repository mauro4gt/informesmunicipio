"""Regresión HTTP. Ejecutar solo contra una instancia descartable con PostgreSQL."""
import io
import json
import os
from urllib.parse import urlencode
from urllib.request import ProxyHandler, Request, build_opener
from zipfile import ZipFile

from app.core.config import settings


def main():
    base = os.environ.get("DOCUMENT_TEST_URL", "http://127.0.0.1:8000")
    opener = build_opener(ProxyHandler({}))

    def request(path, data=None, token=None, method=None, content_type="application/json"):
        headers = {"Content-Type": content_type}
        if token:
            headers["Authorization"] = f"Bearer {token}"
        with opener.open(Request(base + "/api" + path, data, headers, method=method), timeout=60) as response:
            return response.read(), response.headers

    login = urlencode({"username": settings.admin_username, "password": settings.admin_password}).encode()
    body, _ = request("/auth/login", login, content_type="application/x-www-form-urlencoded")
    token = json.loads(body)["access_token"]

    body, _ = request("/informes/next-number?anio=2098", token=token)
    payload = {
        "numero": json.loads(body)["numero"],
        "tipo_intervencion": "Requerimiento",
        "fecha_informe": "2098-01-01",
        "proyecto_nombre": "REGRESION_DOCUMENTAL",
        "incluye_base_datos": True,
        "resultado_final": "LIBERADO EN PRODUCCIÓN",
        "antecedente": "Contenido original del informe",
    }

    def create():
        body, _ = request("/informes", json.dumps(payload).encode(), token)
        return json.loads(body)["id"]

    def download(informe_id, extension):
        body, headers = request(f"/informes/{informe_id}/descargar-{extension}", token=token)
        assert headers.get_filename() == f"{payload['numero']}_REGRESION_DOCUMENTAL.{extension}"
        return body

    def generate(informe_id, extension):
        body, _ = request(f"/informes/{informe_id}/generar-{extension}", b"", token)
        return json.loads(body)[f"{extension}_path"]

    original = create()
    original_docx_path = generate(original, "docx")
    original_pdf_path = generate(original, "pdf")
    original_docx = download(original, "docx")
    original_pdf = download(original, "pdf")
    assert original_pdf.startswith(b"%PDF-")
    request(f"/informes/{original}/anular", b"", token)

    payload["antecedente"] = "Contenido nuevo del informe"
    current = create()
    assert original != current
    assert generate(current, "docx") != original_docx_path
    assert generate(current, "pdf") != original_pdf_path
    current_docx = download(current, "docx")
    current_pdf = download(current, "pdf")

    assert current_pdf.startswith(b"%PDF-") and current_pdf != original_pdf
    for document, text in ((original_docx, "Contenido original"), (current_docx, "Contenido nuevo")):
        with ZipFile(io.BytesIO(document)) as zip_file:
            assert text.encode() in zip_file.read("word/document.xml")
    assert download(original, "docx") == original_docx
    assert download(original, "pdf") == original_pdf
    print("OK: la reutilización conserva ambos DOCX/PDF y sus nombres de descarga.")


if __name__ == "__main__":
    main()
