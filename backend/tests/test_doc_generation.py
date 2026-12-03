from datetime import date

from app.models.componente import Componente
from app.models.compromiso import Compromiso
from app.models.firmante import Firmante
from app.models.informe import Informe
from app.models.script_bd import ScriptBD
from app.services.docx_service import generate_docx
from app.services.pdf_service import generate_pdf


class Obj(dict):
    __getattr__ = dict.get


def make_informe(tmp_path):
    inf = Informe(
        id=9999,
        numero='PRD-PP-2026-0999',
        anio=2026,
        secuencial=999,
        tipo_intervencion='Requerimiento',
        fecha_informe=date(2026, 11, 23),
        numero_informe_cambios='12345',
        proyecto_nombre='PROYECTO_TEST',
        proyecto_version='1.0.0',
        fecha_despliegue_app=date(2026, 11, 23),
        fecha_despliegue_bd=None,
        tecnico_aseguramiento_calidad='QA',
        tecnico_ing_soluciones='DEV',
        tecnico_infraestructura='INFRA',
        tecnico_base_datos='DBA',
        pm_proyecto='PM',
        antecedente='Antecedente de prueba',
        incluye_aplicativo=True,
        incluye_base_datos=False,
        resultado_final='LIBERADO EN PRODUCCIÓN',
        notas_complementarias='',
        estado='Generado',
    )
    inf.componentes = [Componente(orden=1, componente='API', descripcion='Desc', urls='http://x', observaciones='OK')]
    inf.scripts_bd = []
    inf.compromisos = [Compromiso(orden=1, descripcion='Compromiso', responsable='Resp', fecha_maxima=date(2026, 12, 1))]
    inf.firmantes = [Firmante(orden=1, nombre='Firmante', cargo='Cargo')]
    inf.adjuntos = []
    inf.docx_path = None
    inf.pdf_path = None
    return inf


def test_generate_docx(tmp_path, monkeypatch):
    from app.core.config import settings
    monkeypatch.setattr(settings, 'documents_dir', str(tmp_path))
    monkeypatch.setattr(settings, 'templates_dir', '/app/templates')
    inf = make_informe(tmp_path)
    path = generate_docx(inf)
    assert path.endswith('.docx')
    assert (tmp_path / 'informes' / str(inf.id) / 'informe.docx').exists()
