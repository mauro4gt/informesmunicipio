import io
import os
from datetime import date
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor

from app.core.config import settings


def _set_run_font(run, name='Carlito', size=10, bold=False, italic=False, color=None):
    run.font.name = name
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.get_or_add_rFonts()
    rFonts.set(qn('w:ascii'), name)
    rFonts.set(qn('w:hAnsi'), name)
    rFonts.set(qn('w:eastAsia'), name)
    if size:
        run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    if color:
        run.font.color.rgb = color


def _set_paragraph_font(paragraph, name='Carlito', size=10, bold=False, align=None, spacing_before=0, spacing_after=2):
    pf = paragraph.paragraph_format
    pf.space_before = Pt(spacing_before)
    pf.space_after = Pt(spacing_after)
    if align is not None:
        paragraph.alignment = align
    for run in paragraph.runs:
        _set_run_font(run, name=name, size=size, bold=bold)
    return paragraph


def _style_paragraph(paragraph, text=None, name='Carlito', size=10, bold=False, italic=False, align=None, color=None, before=0, after=2):
    if text is not None:
        paragraph.clear()
        run = paragraph.add_run(text)
    else:
        run = paragraph.runs[0] if paragraph.runs else paragraph.add_run('')
    _set_run_font(run, name=name, size=size, bold=bold, italic=italic, color=color)
    pf = paragraph.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    if align is not None:
        paragraph.alignment = align
    return paragraph


def _set_cell_shading(cell, color_hex='D9D9D9'):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), color_hex)
    tcPr.append(shd)


def _set_cell_margins(cell, top=50, start=80, bottom=50, end=80):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for k, v in [('top', top), ('left', start), ('bottom', bottom), ('right', end)]:
        node = OxmlElement(f'w:{k}')
        node.set(qn('w:w'), str(v))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)


def _set_table_borders(table):
    tbl = table._tbl
    tblPr = tbl.tblPr if tbl.tblPr is not None else tbl.add_tblPr()
    borders = OxmlElement('w:tblBorders')
    for edge in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        e = OxmlElement(f'w:{edge}')
        e.set(qn('w:val'), 'single')
        e.set(qn('w:sz'), '4')
        e.set(qn('w:space'), '0')
        e.set(qn('w:color'), '000000')
        borders.append(e)
    tblPr.append(borders)


def _remove_table_borders(table):
    tbl = table._tbl
    tblPr = tbl.tblPr if tbl.tblPr is not None else tbl.add_tblPr()
    borders = OxmlElement('w:tblBorders')
    for edge in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        e = OxmlElement(f'w:{edge}')
        e.set(qn('w:val'), 'nil')
        borders.append(e)
    tblPr.append(borders)


def _cell_text(cell, text, bold=False, size=9, align=WD_ALIGN_PARAGRAPH.LEFT, color=None, name='Carlito', before=0, after=0):
    cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    p = cell.paragraphs[0]
    p.clear()
    run = p.add_run(str(text) if text is not None else '')
    _set_run_font(run, name=name, size=size, bold=bold, color=color)
    p.alignment = align
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(after)
    _set_cell_margins(cell)
    return p


def _add_page_number(paragraph):
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run('Página: ')
    _set_run_font(run, name='Carlito', size=9)
    # PAGE field
    fldChar1 = OxmlElement('w:fldChar')
    fldChar1.set(qn('w:fldCharType'), 'begin')
    instrText = OxmlElement('w:instrText')
    instrText.set(qn('xml:space'), 'preserve')
    instrText.text = ' PAGE '
    fldChar2 = OxmlElement('w:fldChar')
    fldChar2.set(qn('w:fldCharType'), 'end')
    r1 = paragraph.add_run()
    _set_run_font(r1, name='Carlito', size=9)
    r1._r.append(fldChar1)
    r2 = paragraph.add_run()
    _set_run_font(r2, name='Carlito', size=9)
    r2._r.append(instrText)
    r3 = paragraph.add_run()
    _set_run_font(r3, name='Carlito', size=9)
    r3._r.append(fldChar2)
    r4 = paragraph.add_run(' de ')
    _set_run_font(r4, name='Carlito', size=9)
    # NUMPAGES
    for ftype, txt in [('begin', None), (None, ' NUMPAGES '), ('end', None)]:
        r = paragraph.add_run()
        _set_run_font(r, name='Carlito', size=9)
        if ftype:
            fc = OxmlElement('w:fldChar')
            fc.set(qn('w:fldCharType'), ftype)
            r._r.append(fc)
        else:
            it = OxmlElement('w:instrText')
            it.set(qn('xml:space'), 'preserve')
            it.text = txt
            r._r.append(it)


def _find_logo():
    for name in ['logo.png', 'logo.jpg', 'logo.jpeg']:
        p = Path(settings.templates_dir) / name
        if p.exists():
            return str(p)
    # fallback local
    for name in ['logo.png', 'logo.jpg']:
        p = Path(__file__).resolve().parents[3] / 'templates' / name
        if p.exists():
            return str(p)
    return None


def _add_header(section):
    header = section.header
    header.is_linked_to_previous = False
    # clear default paragraph
    for p in header.paragraphs:
        p.clear()
    table = header.add_table(rows=1, cols=3, width=Cm(18.5))
    table.autofit = True
    _set_table_borders(table)
    row = table.rows[0]
    row.height = Cm(1.8)
    left, mid, right = row.cells
    # logo
    left.width = Cm(4.5)
    mid.width = Cm(10.5)
    right.width = Cm(3.5)
    p = left.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(2)
    logo = _find_logo()
    if logo:
        try:
            run = p.add_run()
            run.add_picture(logo, height=Cm(1.2))
        except Exception:
            p.add_run('[LOGO]')
    else:
        _set_run_font(p.add_run('[LOGO]'), size=8)
    _cell_text(mid, 'INFORME DE PASO A PRODUCCIÓN', bold=True, size=12, align=WD_ALIGN_PARAGRAPH.CENTER, name='Carlito')
    mid.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    # page number
    rp = right.paragraphs[0]
    rp.clear()
    _add_page_number(rp)
    right.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    _set_cell_margins(left, 30, 30, 30, 30)
    _set_cell_margins(mid, 30, 30, 30, 30)
    _set_cell_margins(right, 30, 30, 30, 30)

def _add_title(doc, proyecto_nombre):
    p = doc.add_paragraph()
    _style_paragraph(p, 'INFORME DE PUESTA EN PRODUCCIÓN DE SOLUCIÓN', name='Carlito', size=14, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, before=10, after=0)
    p2 = doc.add_paragraph()
    _style_paragraph(p2, (proyecto_nombre or '').upper(), name='Carlito', size=14, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, before=0, after=10)


def _label_value_table(doc, rows):
    table = doc.add_table(rows=len(rows), cols=3)
    table.autofit = True
    _set_table_borders(table)
    for i, (label, value, extra) in enumerate(rows):
        r = table.rows[i]
        c0, c1, c2 = r.cells
        # merge c1-c2 if extra is None sentinel MERGE
        _cell_text(c0, label, bold=True, size=9)
        _set_cell_shading(c0, 'FFFFFF')
        if extra == '__MERGE__':
            c1.merge(c2)
            _cell_text(c1, value or 'N/A', size=9)
        else:
            _cell_text(c1, value or 'N/A', size=9)
            _cell_text(c2, extra if extra is not None else '', size=9)
    # set widths roughly
    for r in table.rows:
        r.cells[0].width = Cm(6.0)
        r.cells[1].width = Cm(6.5)
        r.cells[2].width = Cm(6.0)
    return table


def _section_title(doc, text):
    p = doc.add_paragraph()
    _style_paragraph(p, text, name='Carlito', size=11, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT, before=8, after=4)
    return p


def _add_components_table(doc, componentes):
    headers = ['No.', 'COMPONENTE (SOFTWARE)', 'DESCRIPCIÓN ACLARATORIA DEL COMPONENTE', 'URL', 'OBSERVACIONES']
    rows = max(1, len(componentes))
    table = doc.add_table(rows=1 + rows, cols=5)
    _set_table_borders(table)
    hdr = table.rows[0].cells
    for i, h in enumerate(headers):
        _cell_text(hdr[i], h, bold=True, size=8, align=WD_ALIGN_PARAGRAPH.CENTER)
        _set_cell_shading(hdr[i], 'D9D9D9')
    if not componentes:
        _cell_text(table.rows[1].cells[0], '1', size=8, align=WD_ALIGN_PARAGRAPH.CENTER)
        table.rows[1].cells[1].merge(table.rows[1].cells[4])
        _cell_text(table.rows[1].cells[1], 'No aplica', size=8)
    else:
        for idx, c in enumerate(componentes, start=1):
            row = table.rows[idx].cells
            _cell_text(row[0], str(idx), size=8, align=WD_ALIGN_PARAGRAPH.CENTER)
            _cell_text(row[1], c.componente, size=8)
            _cell_text(row[2], c.descripcion or '', size=8)
            _cell_text(row[3], c.urls or '', size=8)
            _cell_text(row[4], c.observaciones or '', size=8)
    return table


def _add_bd_table(doc, scripts):
    headers = ['No.', 'SCRIPT', 'Observaciones']
    rows = max(1, len(scripts))
    table = doc.add_table(rows=1 + rows, cols=3)
    _set_table_borders(table)
    hdr = table.rows[0].cells
    for i, h in enumerate(headers):
        _cell_text(hdr[i], h, bold=True, size=8, align=WD_ALIGN_PARAGRAPH.CENTER)
        _set_cell_shading(hdr[i], 'D9D9D9')
    if not scripts:
        table.rows[1].cells[0].merge(table.rows[1].cells[2])
        _cell_text(table.rows[1].cells[0], 'No aplica', size=8)
    else:
        for idx, s in enumerate(scripts, start=1):
            row = table.rows[idx].cells
            script_txt = '\n'.join([x for x in [s.script_nombre, s.ruta_script, s.descripcion] if x])
            obs = s.observaciones or ''
            _cell_text(row[0], str(idx), size=8, align=WD_ALIGN_PARAGRAPH.CENTER)
            _cell_text(row[1], script_txt, size=8)
            _cell_text(row[2], obs, size=8)
    return table

def _add_result_box(doc, resultado):
    table = doc.add_table(rows=1, cols=2)
    _set_table_borders(table)
    c0, c1 = table.rows[0].cells
    _cell_text(c0, 'RESULTADO FINAL DE LA IMPLEMENTACIÓN\n(LIBERADA EN PRODUCCIÓN / NO LIBERADA EN PRODUCCIÓN)', bold=True, size=9, align=WD_ALIGN_PARAGRAPH.CENTER)
    _set_cell_shading(c0, 'D9D9D9')
    color = RGBColor(0x00, 0x00, 0xFF)
    _cell_text(c1, resultado or '', bold=True, size=11, align=WD_ALIGN_PARAGRAPH.CENTER, color=color)
    c0.width = Cm(11)
    c1.width = Cm(7.5)
    return table


def _add_commitments(doc, compromisos):
    # guide lines in blue
    for txt in [
        'Describir el soporte o mantenimiento que el proveedor interno / externo efectuará a futuro',
        'Describir las acciones ejecutivas y/o administrativas que complementarán al paso a producción para garantizar su sostenibilidad',
    ]:
        p = doc.add_paragraph()
        _style_paragraph(p, txt, size=8, italic=True, color=RGBColor(0x00, 0x00, 0xFF), before=0, after=1)
    headers = ['No.', 'DESCRIPCIÓN COMPROMISO POST-PASO A PRODUCCION', 'RESPONSABLE', 'FECHA MAXIMA']
    n = max(1, len(compromisos))
    table = doc.add_table(rows=1 + n, cols=4)
    _set_table_borders(table)
    for i, h in enumerate(headers):
        _cell_text(table.rows[0].cells[i], h, bold=True, size=8, align=WD_ALIGN_PARAGRAPH.CENTER)
        _set_cell_shading(table.rows[0].cells[i], 'D9D9D9')
    if not compromisos:
        r = table.rows[1].cells
        _cell_text(r[0], '1', size=8, align=WD_ALIGN_PARAGRAPH.CENTER)
        _cell_text(r[1], '', size=8)
        _cell_text(r[2], '', size=8)
        _cell_text(r[3], '', size=8)
    else:
        for i, c in enumerate(compromisos, start=1):
            r = table.rows[i].cells
            _cell_text(r[0], str(i), size=8, align=WD_ALIGN_PARAGRAPH.CENTER)
            _cell_text(r[1], c.descripcion or '', size=8)
            _cell_text(r[2], c.responsable or '', size=8)
            _cell_text(r[3], c.fecha_maxima or '', size=8)
    return table


def _add_signatures(doc, firmantes):
    # 2 columns layout, rows as needed
    cols = 2
    rows_n = (len(firmantes) + cols - 1) // cols if firmantes else 1
    table = doc.add_table(rows=rows_n, cols=cols)
    _remove_table_borders(table)
    for i in range(rows_n):
        for j in range(cols):
            idx = i * cols + j
            cell = table.rows[i].cells[j]
            cell.vertical_alignment = WD_ALIGN_VERTICAL.BOTTOM
            p = cell.paragraphs[0]
            p.clear()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(30)
            p.paragraph_format.space_after = Pt(0)
            if idx < len(firmantes):
                f = firmantes[idx]
                run = p.add_run('\n\n\n…………………………………………….')
                _set_run_font(run, size=10)
                p.add_run('\n')
                r2 = p.add_run(f.nombre or '')
                _set_run_font(r2, size=10, bold=True)
                p.add_run('\n')
                r3 = p.add_run(f.cargo or '')
                _set_run_font(r3, size=9)
            else:
                p.add_run('')
    return table


def _safe_date(d):
    if not d:
        return 'N/A'
    if isinstance(d, date):
        return d.strftime('%Y/%m/%d')
    return str(d)


def generate_docx(informe) -> str:
    """Genera el DOCX del informe y retorna la ruta absoluta."""
    doc = Document()
    section = doc.sections[0]
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.left_margin = Cm(2.0)
    section.right_margin = Cm(2.0)
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(2.0)

    normal = doc.styles['Normal']
    normal.font.name = 'Carlito'
    normal._element.rPr.rFonts.set(qn('w:ascii'), 'Carlito')
    normal._element.rPr.rFonts.set(qn('w:hAnsi'), 'Carlito')
    normal.font.size = Pt(10)

    _add_header(section)
    _add_title(doc, informe.proyecto_nombre)

    tipo_req = '[ X ]' if informe.tipo_intervencion == 'Requerimiento' else '[  ]'
    tipo_inc = '[ X ]' if informe.tipo_intervencion == 'Incidente' else '[  ]'
    fecha_app = _safe_date(informe.fecha_despliegue_app)
    fecha_bd = _safe_date(informe.fecha_despliegue_bd)
    fecha_dep = []
    if informe.fecha_despliegue_app:
        fecha_dep.append(f"APP: {fecha_app}")
    if informe.fecha_despliegue_bd:
        fecha_dep.append(f"BD: {fecha_bd}")
    fecha_dep_txt = '\n'.join(fecha_dep) if fecha_dep else 'N/A'

    rows = [
        ('Tipo de Intervención', f'Requerimiento  {tipo_req}', f'Incidente             {tipo_inc}'),
        ('Número de Informe', informe.numero, '__MERGE__'),
        ('Fecha de informe:', _safe_date(informe.fecha_informe), '__MERGE__'),
        ('Número de Informe de cambios', informe.numero_informe_cambios or 'N/A', '__MERGE__'),
        ('Proyecto TIC (nombre, versión)', f"{informe.proyecto_nombre}{', ' + informe.proyecto_version if informe.proyecto_version else ''}", '__MERGE__'),
        ('Fecha de la Despliegue', fecha_dep_txt, '__MERGE__'),
        ('Técnico de Aseguramiento de Calidad', informe.tecnico_aseguramiento_calidad or 'N/A', '__MERGE__'),
        ('Técnico de Ing. Soluciones', informe.tecnico_ing_soluciones or 'N/A', '__MERGE__'),
        ('Técnico de Infraestructura', informe.tecnico_infraestructura or 'N/A', '__MERGE__'),
        ('Técnico de Base de Datos', informe.tecnico_base_datos or 'N/A', '__MERGE__'),
        ('PM del Proyecto', informe.pm_proyecto or 'N/A', '__MERGE__'),
    ]
    _label_value_table(doc, rows)

    # 1. ANTECEDENTE
    _section_title(doc, '1. ANTECEDENTE (Descripción en resumen de la implementación solicitada)')
    p = doc.add_paragraph(informe.antecedente or '')
    _style_paragraph(p, None, size=9, before=0, after=6)
    for adj in [a for a in getattr(informe, 'adjuntos', []) if a.tipo == 'antecedente']:
        if adj.ruta_archivo and os.path.exists(adj.ruta_archivo):
            try:
                pic_p = doc.add_paragraph()
                pic_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                run = pic_p.add_run()
                run.add_picture(adj.ruta_archivo, width=Cm(15.5))
            except Exception:
                pass

    # 2. DESCRIPCION COMPONENTES
    _section_title(doc, '2. DESCRIPCION DE LOS COMPONENTES IMPLEMENTADOS')
    comps = list(informe.componentes) if informe.incluye_aplicativo else []
    _add_components_table(doc, comps)
    if not informe.incluye_aplicativo:
        pna = doc.add_paragraph('No aplica')
        _style_paragraph(pna, None, size=9)

    # 3. BASE DE DATOS
    _section_title(doc, '3. BASE DE DATOS')
    scripts = list(informe.scripts_bd) if informe.incluye_base_datos else []
    _add_bd_table(doc, scripts)
    texto_bd = (getattr(informe, 'evidencia_bd_descripcion', '') or '').strip()
    if texto_bd:
        p_bd = doc.add_paragraph(texto_bd)
        _style_paragraph(p_bd, None, size=9)
    for adj in [a for a in getattr(informe, 'adjuntos', []) if a.tipo == 'evidencia_bd']:
        if adj.ruta_archivo and os.path.exists(adj.ruta_archivo):
            try:
                pic_p = doc.add_paragraph()
                pic_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                run = pic_p.add_run()
                run.add_picture(adj.ruta_archivo, width=Cm(15.5))
            except Exception:
                pass
    if not informe.incluye_base_datos:
        pna2 = doc.add_paragraph('No aplica')
        _style_paragraph(pna2, None, size=9)

    # 4. RESULTADO
    _section_title(doc, '4. RESULTADO FINAL')
    _add_result_box(doc, informe.resultado_final)

    # 5. COMPROMISOS
    _section_title(doc, '5. COMPROMISOS COMPLEMENTARIOS A CUMPLIR POSTERIOR AL PASO A PRODUCCION')
    _add_commitments(doc, list(informe.compromisos))

    # 6. NOTAS
    _section_title(doc, '6. NOTAS COMPLEMENTARIAS DE LA IMPLEMENTACIÓN')
    nota = (informe.notas_complementarias or '').strip() or 'Ninguna'
    pn = doc.add_paragraph(nota)
    _style_paragraph(pn, None, size=9)

    # 7. FIRMAS
    _section_title(doc, '7. FIRMAS DE RESPONSABILIDAD')
    _add_signatures(doc, list(informe.firmantes))

    # save
    docs_dir = Path(settings.documents_dir)
    docs_dir.mkdir(parents=True, exist_ok=True)
    safe_project = ''.join(ch for ch in (informe.proyecto_nombre or 'PROYECTO') if ch.isalnum() or ch in ('-', '_')).strip('_') or 'PROYECTO'
    filename = f"{informe.numero}_{safe_project}.docx"
    out_path = docs_dir / filename
    doc.save(str(out_path))
    return str(out_path)
