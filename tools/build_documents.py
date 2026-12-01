"""Buat ulang laporan dan rundown video DOCX/PDF dari Markdown.

Tidak membutuhkan Word/LibreOffice/Pandoc. Gunakan requirements-dev.txt.
Font DejaVu lokal memiliki lisensi di assets/fonts/LICENSE-DejaVu.txt.
"""
from __future__ import annotations

import json
import re
from html import escape
from pathlib import Path

from PIL import Image as PILImage, ImageDraw, ImageFont
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    Image, KeepTogether, PageBreak, Paragraph, Preformatted, SimpleDocTemplate,
    Spacer, Table, TableStyle,
)

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
EVIDENCE = DOCS / "evidence"
FONTS = ROOT / "assets/fonts"
GREEN = "245C44"
INK = "253C30"
SAGE = "718569"
ORANGE = "C78146"


def font(size, bold=False, mono=False):
    filename = "DejaVuSansMono.ttf" if mono else "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    return ImageFont.truetype(str(FONTS / filename), size)


def draw_assets():
    """Diagram arsitektur dan peta ilustratif dari data lokal, tanpa jaringan."""
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    image = PILImage.new("RGB", (1800, 900), "#EDF3E8")
    d = ImageDraw.Draw(image)
    geo = json.loads((ROOT / "data/basemap.geojson").read_text())
    project = lambda p: ((p[0] - 93) / 50 * 1800, (9 - p[1]) / 24 * 900)
    for feature in geo["features"]:
        geom = feature["geometry"]
        polygons = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
        is_indonesia = feature["properties"]["name"] == "Indonesia"
        for poly in polygons:
            points = [project(p) for p in poly[0]]
            d.polygon(points, fill="#A5BE92" if is_indonesia else "#E0E8DA", outline="#C8D8BE")
    import csv
    with (ROOT / "data/lokasi.csv").open(encoding="utf-8") as file:
        for row in csv.DictReader(file):
            if row["jenis"] == "Kampus":
                x, y = project((float(row["longitude"]), float(row["latitude"])))
                d.ellipse((x-12, y-12, x+12, y+12), fill="#245C44", outline="white", width=4)
    d.rounded_rectangle((55, 52, 630, 135), 30, fill="#245C44")
    d.text((85, 75), "ATLAS POTENSI LOKAL / INDONESIA", font=font(23, True), fill="white")
    d.text((68, 804), "36 TITIK DEMO    /    12 KOTA & KAWASAN", font=font(27, True), fill="#245C44")
    d.text((68, 851), "Made with Natural Earth · kontur ilustratif, bukan batas resmi", font=font(19), fill="#64795A")
    image.save(EVIDENCE / "peta_sampul.png")

    image = PILImage.new("RGB", (1800, 680), "#F4F7EF")
    d = ImageDraw.Draw(image)
    d.text((50, 28), "ARSITEKTUR / NUSAPETA", font=font(27, True), fill="#245C44")
    d.text((50, 620), "Dataset dan indeks berada di memori sesi · CSV/GeoJSON dapat diekspor", font=font(22), fill="#6F8165")

    def box(x, y, w, h, title, sub, dark=False):
        d.rounded_rectangle((x, y, x+w, y+h), 18, fill="#245C44" if dark else "white", outline="#CEDCC4", width=2)
        d.text((x+20, y+23), title, font=font(25, True), fill="white" if dark else "#245C44")
        for i, text in enumerate(sub.split("\n")):
            d.text((x+20, y+64+i*27), text, font=font(20), fill="#DCE9D2" if dark else "#718569")

    def arrow(points, fill="#94AA84"):
        d.line(points, fill=fill, width=5)
        x, y = points[-1]
        px, py = points[-2]
        if x > px:
            triangle = [(x,y), (x-14,y-9), (x-14,y+9)]
        elif x < px:
            triangle = [(x,y), (x+14,y-9), (x+14,y+9)]
        elif y > py:
            triangle = [(x,y), (x-9,y-14), (x+9,y-14)]
        else:
            triangle = [(x,y), (x-9,y+14), (x+9,y+14)]
        d.polygon(triangle, fill=fill)

    box(45, 250, 245, 130, "CSV", "Demo / unggahan")
    box(345, 250, 245, 130, "Validasi", "Skema, koordinat")
    box(645, 250, 260, 130, "Data aktif", "Sumber tunggal", True)
    box(1000, 110, 325, 130, "Filter + jarak", "Haversine / kandidat")
    box(1000, 420, 325, 130, "Indeks TF-IDF", "Seluruh data aktif")
    box(1430, 90, 325, 120, "Peta + detail", "Folium / Leaflet")
    box(1430, 295, 325, 120, "Rekomendasi", "Cosine + kedekatan")
    box(1430, 500, 325, 100, "Ekspor", "CSV / GeoJSON")
    arrow([(290,315),(345,315)])
    arrow([(590,315),(645,315)])
    arrow([(905,315),(950,315),(950,175),(1000,175)])
    arrow([(905,315),(950,315),(950,485),(1000,485)])
    arrow([(1325,175),(1370,175),(1370,150),(1430,150)])
    arrow([(1325,175),(1370,175),(1370,340),(1430,340)])
    arrow([(1325,175),(1348,175),(1348,550),(1430,550)])
    arrow([(1325,485),(1400,485),(1400,380),(1430,380)], fill="#C78146")
    image.save(EVIDENCE / "arsitektur.png")


def parse_markdown(text):
    """Subset Markdown yang dipakai oleh dokumen proyek, tanpa pustaka eksternal."""
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if not line:
            i += 1
            continue
        if line == "<!-- pagebreak -->":
            yield ("break", "")
            i += 1
        elif line.startswith("```"):
            code = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code.append(lines[i])
                i += 1
            yield ("code", "\n".join(code))
            i += 1
        elif re.match(r"^#{1,6} ", line):
            level = len(line) - len(line.lstrip("#"))
            yield ("heading", (level, line[level:].strip()))
            i += 1
        elif line.startswith("!["):
            match = re.match(r"!\[(.*?)\]\((.*?)\)", line)
            if match:
                yield ("image", (match[1], match[2]))
            i += 1
        elif line.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                cells = [cell.strip() for cell in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-+:?", cell.replace(" ", "")) for cell in cells):
                    rows.append(cells)
                i += 1
            yield ("table", rows)
        elif line.startswith("- ") or re.match(r"^\d+\. ", line):
            yield ("list", line)
            i += 1
        else:
            paragraph = [line.removeprefix("> ")]
            i += 1
            while i < len(lines) and lines[i].strip() and not re.match(r"^(#|```|\||!\[|<!--|- |\d+\. )", lines[i].strip()):
                paragraph.append(lines[i].strip())
                i += 1
            yield ("paragraph", " ".join(paragraph))


def clean(text):
    text = re.sub(r"\[([^]]+)\]\(([^)]+)\)", r"\1 (\2)", text)
    return text.replace("**", "").replace("`", "")


def pdf_rich(text):
    text = escape(text)
    text = re.sub(r"`([^`]+)`", r'<font name="NusaMono" color="#3A6148">\1</font>', text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"\[([^]]+)\]\((https?://[^)]+)\)", r'<link href="\2" color="#245C44">\1</link>', text)
    return text


def docx_rich(paragraph, text):
    pattern = r"(\*\*.*?\*\*|`[^`]+`)"
    for part in re.split(pattern, text):
        run = paragraph.add_run(clean(part))
        if part.startswith("**"):
            run.bold = True
        if part.startswith("`"):
            run.font.name = "DejaVu Sans Mono"
            run.font.size = Pt(8.5)
            run.font.color.rgb = RGBColor.from_string(GREEN)


def table_ratios(rows):
    n = len(rows[0])
    if n == 3:
        if rows[0][0] == "Modul":
            return [0.27, 0.26, 0.47]
        if rows[0][0] == "Waktu":
            return [0.14, 0.24, 0.62]
        if rows[0][0] == "Kode":
            return [0.10, 0.28, 0.62]
        if rows[0][1] == "Jumlah":
            return [0.27, 0.13, 0.60]
        return [0.22, 0.27, 0.51]
    if n == 2:
        return [0.28, 0.72]
    return [1/n] * n


def docx_set_cell_bg(cell, color):
    prop = cell._tc.get_or_add_tcPr()
    node = OxmlElement("w:shd")
    node.set(qn("w:fill"), color)
    prop.append(node)


def build_docx(source, tokens, video=False):
    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Cm(21)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(1.8)
    sec.bottom_margin = Cm(1.8)
    sec.left_margin = Cm(1.9)
    sec.right_margin = Cm(1.9)
    sec.header_distance = Cm(0.8)
    sec.footer_distance = Cm(0.8)
    sec.different_first_page_header_footer = True
    normal = doc.styles["Normal"]
    normal.font.name = "DejaVu Sans"
    normal.font.size = Pt(10)
    normal.font.color.rgb = RGBColor.from_string(INK)
    normal.paragraph_format.space_after = Pt(7)
    normal.paragraph_format.line_spacing = 1.12
    normal.paragraph_format.widow_control = True
    for name, size in [("Heading 1", 18), ("Heading 2", 12.5), ("Heading 3", 11)]:
        style = doc.styles[name]
        style.font.name = "DejaVu Sans"
        style.font.size = Pt(size)
        style.font.color.rgb = RGBColor.from_string(GREEN)
        style.paragraph_format.space_before = Pt(13)
        style.paragraph_format.space_after = Pt(7)
        style.paragraph_format.keep_with_next = True
    hp = sec.header.paragraphs[0]
    hp.text = "NUSAPETA  /  " + ("VIDEO PRESENTASI" if video else "LAPORAN PROYEK")
    hp.runs[0].font.size = Pt(8)
    hp.runs[0].font.color.rgb = RGBColor.from_string(SAGE)
    fp = sec.footer.paragraphs[0]
    fp.add_run("Student project kit · v1.0                                      ").font.size = Pt(8)
    field = OxmlElement("w:fldSimple")
    field.set(qn("w:instr"), "PAGE")
    fp._p.append(field)

    p = doc.add_paragraph("NUSAPETA / PROJECT KIT 01")
    p.runs[0].font.size = Pt(9)
    p.runs[0].font.color.rgb = RGBColor.from_string(SAGE)
    doc.add_paragraph("")
    p = doc.add_paragraph()
    run = p.add_run("NusaPeta.")
    run.font.size = Pt(46)
    run.font.bold = True
    run.font.color.rgb = RGBColor.from_string(GREEN)
    p = doc.add_paragraph("Memetakan potensi lokal.\nMenghubungkan ruang belajar.")
    p.runs[0].font.size = Pt(18)
    p.runs[0].font.color.rgb = RGBColor.from_string(SAGE)
    p = doc.add_paragraph("VIDEO PRESENTASI / RUNDOWN 8 MENIT" if video else "LAPORAN PROYEK / PYTHON + STREAMLIT")
    p.runs[0].font.size = Pt(10)
    p.runs[0].bold = True
    p.runs[0].font.color.rgb = RGBColor.from_string(ORANGE)
    doc.add_picture(str(EVIDENCE / "peta_sampul.png"), width=Cm(17.1))
    doc.add_paragraph("Peta interaktif UMKM dan kampus Indonesia\ndengan rekomendasi berbasis konten.")
    doc.add_paragraph("8 menit · 9 segmen · 16:9" if video else "36 titik demo · 81 tes otomatis · 11 pemeriksaan browser")
    doc.add_paragraph("Nama / NIM: __________________________________\nProgram studi / institusi: _______________________\nMata kuliah / dosen: ___________________________")
    p = doc.add_paragraph("30 November 2026 · Versi 1.0\nData pembelajaran; bukan direktori resmi.\nIsi identitas dan URL deployment sesuai pekerjaan nyata.")
    for run in p.runs:
        run.font.size = Pt(9)
        run.font.color.rgb = RGBColor.from_string(SAGE)
    doc.add_page_break()

    for kind, value in tokens:
        if kind == "heading":
            level, text = value
            if level == 1:
                continue
            doc.add_heading(clean(text), level=min(level-1, 3))
        elif kind == "paragraph":
            docx_rich(doc.add_paragraph(), value)
        elif kind == "list":
            if value.startswith("- "):
                p = doc.add_paragraph(style="List Bullet")
                docx_rich(p, value[2:])
            else:
                docx_rich(doc.add_paragraph(), value)
        elif kind == "break":
            doc.add_page_break()
        elif kind == "code":
            p = doc.add_paragraph()
            p.paragraph_format.space_after = Pt(9)
            p.paragraph_format.line_spacing = 1.0
            prop = p._p.get_or_add_pPr()
            shade = OxmlElement("w:shd")
            shade.set(qn("w:fill"), "EEF3E9")
            prop.append(shade)
            run = p.add_run(value)
            run.font.name = "DejaVu Sans Mono"
            run.font.size = Pt(8)
        elif kind == "image":
            _, rel = value
            target = source.parent / rel
            if target.exists():
                with PILImage.open(target) as im:
                    w, h = im.size
                width = min(17.0, 22.0 * w / h)
                doc.add_picture(str(target), width=Cm(width))
        elif kind == "table":
            rows = value
            ratios = table_ratios(rows)
            table = doc.add_table(rows=0, cols=len(rows[0]))
            table.alignment = WD_TABLE_ALIGNMENT.CENTER
            table.autofit = False
            for col, ratio in zip(table.columns, ratios):
                col.width = Cm(17.1*ratio)
            for row_index, row in enumerate(rows):
                cells = table.add_row().cells
                for j, text in enumerate(row):
                    cells[j].width = Cm(17.1 * ratios[j])
                    p = cells[j].paragraphs[0]
                    p.paragraph_format.space_after = Pt(5)
                    p.paragraph_format.space_before = Pt(5)
                    docx_rich(p, text)
                    for run in p.runs:
                        run.font.size = Pt(8.6)
                        if row_index == 0:
                            run.font.color.rgb = RGBColor(255,255,255)
                            run.bold = True
                    docx_set_cell_bg(cells[j], GREEN if row_index == 0 else ("F0F4EB" if row_index % 2 else "FFFFFF"))
                if row_index == 0:
                    repeat = OxmlElement("w:tblHeader")
                    table.rows[0]._tr.get_or_add_trPr().append(repeat)
            doc.add_paragraph()
    doc.core_properties.title = "NusaPeta — " + ("Video Presentasi" if video else "Laporan Proyek")
    doc.core_properties.subject = "Proyek mahasiswa: peta UMKM/kampus, Streamlit, dan rekomendasi ML"
    doc.core_properties.author = "NusaPeta Project Contributors — lengkapi identitas mahasiswa"
    doc.save(source.with_suffix(".docx"))


def build_pdf(source, tokens, video=False):
    for name, file in [("Nusa", "DejaVuSans.ttf"), ("NusaBold", "DejaVuSans-Bold.ttf"), ("NusaMono", "DejaVuSansMono.ttf")]:
        if name not in pdfmetrics.getRegisteredFontNames():
            pdfmetrics.registerFont(TTFont(name, str(FONTS/file)))
    pdfmetrics.registerFontFamily("Nusa", normal="Nusa", bold="NusaBold", italic="Nusa", boldItalic="NusaBold")
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle("BodyNusa", fontName="Nusa", fontSize=10, leading=15, textColor=colors.HexColor("#"+INK), spaceAfter=8, splitLongWords=True, allowWidows=0, allowOrphans=0))
    styles.add(ParagraphStyle("H1Nusa", parent=styles["BodyNusa"], fontName="NusaBold", fontSize=18, leading=23, textColor=colors.HexColor("#"+GREEN), spaceBefore=15, spaceAfter=10, keepWithNext=True))
    styles.add(ParagraphStyle("H2Nusa", parent=styles["H1Nusa"], fontSize=12, leading=17, spaceBefore=10, spaceAfter=6))
    styles.add(ParagraphStyle("TableNusa", parent=styles["BodyNusa"], fontSize=8.3, leading=11.5, spaceAfter=0))
    styles.add(ParagraphStyle("TableHeadNusa", parent=styles["TableNusa"], fontName="NusaBold", textColor=colors.white))
    styles.add(ParagraphStyle("CodeNusa", fontName="NusaMono", fontSize=7.9, leading=11, textColor=colors.HexColor("#284631"), backColor=colors.HexColor("#EEF3E9"), borderPadding=9, spaceBefore=5, spaceAfter=12))
    styles.add(ParagraphStyle("EyebrowNusa", parent=styles["BodyNusa"], fontName="NusaBold", fontSize=9, leading=14, textColor=colors.HexColor("#"+SAGE), spaceAfter=12))
    styles.add(ParagraphStyle("CoverTitleNusa", parent=styles["H1Nusa"], fontSize=49, leading=58, spaceAfter=13))
    styles.add(ParagraphStyle("CoverSubtitleNusa", parent=styles["BodyNusa"], fontSize=20, leading=29, textColor=colors.HexColor("#"+SAGE), spaceAfter=20))
    width = 17.2*cm
    flow = [Spacer(1, 0.4*cm), Paragraph("NUSAPETA / PROJECT KIT 01", styles["EyebrowNusa"]), Spacer(1, 0.5*cm)]
    flow += [Paragraph("NusaPeta.", styles["CoverTitleNusa"]), Paragraph("Memetakan potensi lokal.<br/>Menghubungkan ruang belajar.", styles["CoverSubtitleNusa"])]
    label = "VIDEO PRESENTASI / RUNDOWN 8 MENIT" if video else "LAPORAN PROYEK / PYTHON + STREAMLIT"
    flow += [Paragraph(label, styles["EyebrowNusa"]), Spacer(1,0.2*cm), Image(str(EVIDENCE/"peta_sampul.png"), width=width, height=width/2), Spacer(1,0.6*cm)]
    flow.append(Paragraph("Peta interaktif UMKM dan kampus Indonesia<br/>dengan rekomendasi berbasis konten.", styles["BodyNusa"]))
    flow.append(Paragraph("<b>8 menit · 9 segmen · 16:9</b>" if video else "<b>36 titik demo · 81 tes otomatis · 11 pemeriksaan browser</b>", styles["BodyNusa"]))
    flow.append(Spacer(1,0.3*cm))
    flow.append(Paragraph("Nama / NIM: __________________________________<br/>Program studi / institusi: _______________________<br/>Mata kuliah / dosen: ___________________________", styles["BodyNusa"]))
    flow.append(Spacer(1,0.3*cm))
    flow.append(Paragraph("30 November 2026 · Versi 1.0<br/>Data pembelajaran; bukan direktori resmi.<br/>Isi identitas dan URL deployment sesuai pekerjaan nyata.", styles["EyebrowNusa"]))
    flow.append(PageBreak())

    for kind, value in tokens:
        if kind == "heading":
            level, text = value
            if level != 1:
                flow.append(Paragraph(pdf_rich(text), styles["H1Nusa" if level == 2 else "H2Nusa"]))
        elif kind == "paragraph":
            flow.append(Paragraph(pdf_rich(value), styles["BodyNusa"]))
        elif kind == "list":
            if value.startswith("- "):
                flow.append(Paragraph(pdf_rich(value[2:]), styles["BodyNusa"], bulletText="•"))
            else:
                flow.append(Paragraph(pdf_rich(value), styles["BodyNusa"]))
        elif kind == "break":
            flow.append(PageBreak())
        elif kind == "code":
            flow.append(Preformatted(value, styles["CodeNusa"], maxLineLength=91))
        elif kind == "image":
            _, rel = value
            target = source.parent / rel
            if target.exists():
                with PILImage.open(target) as im:
                    w, h = im.size
                img_width = min(width, 21.5*cm*w/h)
                flow.append(Image(str(target), width=img_width, height=img_width*h/w))
                flow.append(Spacer(1,0.2*cm))
        elif kind == "table":
            rows = value
            ratios = table_ratios(rows)
            contents = [[Paragraph(pdf_rich(v), styles["TableHeadNusa" if i == 0 else "TableNusa"]) for v in row] for i, row in enumerate(rows)]
            table = Table(contents, colWidths=[width*r for r in ratios], repeatRows=1, hAlign="LEFT")
            table.setStyle(TableStyle([
                ("BACKGROUND",(0,0),(-1,0),colors.HexColor("#"+GREEN)),
                ("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.HexColor("#EFF4EA"),colors.white]),
                ("LINEBELOW",(0,0),(-1,0),0.5,colors.HexColor("#"+GREEN)),
                ("VALIGN",(0,0),(-1,-1),"TOP"),
                ("LEFTPADDING",(0,0),(-1,-1),8), ("RIGHTPADDING",(0,0),(-1,-1),8),
                ("TOPPADDING",(0,0),(-1,-1),6), ("BOTTOMPADDING",(0,0),(-1,-1),6),
            ]))
            flow.extend([table, Spacer(1,0.35*cm)])

    def page_design(canvas, doc):
        canvas.saveState()
        if doc.page == 1:
            canvas.setFillColor(colors.HexColor("#F4F7EF"))
            canvas.rect(0,0,A4[0],A4[1],fill=1,stroke=0)
            canvas.setFillColor(colors.HexColor("#"+GREEN))
            canvas.rect(0,A4[1]-10,A4[0],10,fill=1,stroke=0)
        else:
            canvas.setFont("Nusa",8)
            canvas.setFillColor(colors.HexColor("#"+SAGE))
            canvas.drawString(1.9*cm, A4[1]-1.1*cm, "NUSAPETA / " + ("VIDEO PRESENTASI" if video else "LAPORAN PROYEK"))
            canvas.setStrokeColor(colors.HexColor("#DCE5D5"))
            canvas.setLineWidth(0.5)
            canvas.line(1.9*cm,1.4*cm,A4[0]-1.9*cm,1.4*cm)
            canvas.drawString(1.9*cm,1*cm,"Student project kit · v1.0 / 2026")
            canvas.drawRightString(A4[0]-1.9*cm,1*cm,str(doc.page))
        canvas.restoreState()

    doc = SimpleDocTemplate(
        str(source.with_suffix(".pdf")), pagesize=A4,
        rightMargin=1.9*cm, leftMargin=1.9*cm, topMargin=1.8*cm, bottomMargin=1.9*cm,
        title="NusaPeta — " + ("Video Presentasi" if video else "Laporan Proyek"),
        author="NusaPeta Project Contributors — lengkapi identitas mahasiswa",
    )
    doc.build(flow, onFirstPage=page_design, onLaterPages=page_design)


def main():
    draw_assets()
    for filename, video in [("LAPORAN_PROYEK.md", False), ("VIDEO_PRESENTASI.md", True)]:
        source = DOCS / filename
        tokens = list(parse_markdown(source.read_text(encoding="utf-8")))
        build_docx(source, tokens, video)
        build_pdf(source, tokens, video)
        print(f"Selesai: {source.stem}.docx dan {source.stem}.pdf")


if __name__ == "__main__":
    main()
