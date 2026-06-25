#!/usr/bin/env python3
"""将智能体安全产品方案 Markdown 母稿生成正式 Word 文档。"""
# Copyright: zhengcandan

from __future__ import annotations

import argparse
import re
import zipfile
from pathlib import Path
import sys

from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor


BLACK = RGBColor(0, 0, 0)
DARK = RGBColor(34, 43, 53)
MUTED = RGBColor(91, 103, 117)
TITLE_BLUE = RGBColor(31, 78, 121)
LIGHT_BLUE = "EAF2F8"
LIGHT_GRAY = "F4F6F9"

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

try:
    from architecture_diagram_builder import render_flow, render_layered, FLOW_TEMPLATES, TEMPLATES
except Exception:  # pragma: no cover - optional image generation fallback
    render_flow = None
    render_layered = None
    FLOW_TEMPLATES = {}
    TEMPLATES = {}


def set_run_font(run, size=None, bold=None, color=None, east_asia="宋体", ascii_font="Arial"):
    run.font.name = ascii_font
    run._element.rPr.rFonts.set(qn("w:eastAsia"), east_asia)
    run._element.rPr.rFonts.set(qn("w:ascii"), ascii_font)
    run._element.rPr.rFonts.set(qn("w:hAnsi"), ascii_font)
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if color is not None:
        run.font.color.rgb = color


def set_cell_shading(cell, fill: str):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_margins(cell, top=100, start=120, bottom=100, end=120):
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for key, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tc_mar.find(qn(f"w:{key}"))
        if node is None:
            node = OxmlElement(f"w:{key}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def add_page_number(paragraph):
    paragraph.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = paragraph.add_run("第 ")
    set_run_font(run, 9, color=MUTED)
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = "PAGE"
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    paragraph._p.append(fld_begin)
    paragraph._p.append(instr)
    paragraph._p.append(fld_end)
    run = paragraph.add_run(" 页")
    set_run_font(run, 9, color=MUTED)


def configure_document(doc: Document):
    section = doc.sections[0]
    # 参考客户对外方案模板：A4、上下约 1 英寸、左右约 1.25 英寸。
    section.page_width = Cm(21)
    section.page_height = Cm(29.7)
    section.top_margin = Inches(1.0)
    section.bottom_margin = Inches(1.0)
    section.left_margin = Inches(1.25)
    section.right_margin = Inches(1.25)
    section.header_distance = Inches(0.49)
    section.footer_distance = Inches(0.49)

    normal = doc.styles["Normal"]
    normal.font.name = "Arial"
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    normal._element.rPr.rFonts.set(qn("w:ascii"), "Arial")
    normal._element.rPr.rFonts.set(qn("w:hAnsi"), "Arial")
    normal.font.size = Pt(12)
    normal.font.color.rgb = BLACK
    normal.paragraph_format.space_after = Pt(0)
    normal.paragraph_format.line_spacing = 1.5
    normal.paragraph_format.first_line_indent = Pt(24)
    normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    heading_specs = [
        ("Heading 1", 22, BLACK, 3, 3),
        ("Heading 2", 16, BLACK, 3, 3),
        ("Heading 3", 15, BLACK, 3, 3),
    ]
    for style_name, size, color, before, after in heading_specs:
        style = doc.styles[style_name]
        style.font.name = "Arial"
        style._element.rPr.rFonts.set(qn("w:eastAsia"), "黑体")
        style._element.rPr.rFonts.set(qn("w:ascii"), "Arial")
        style._element.rPr.rFonts.set(qn("w:hAnsi"), "Arial")
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = color
        style.paragraph_format.space_before = Pt(before)
        style.paragraph_format.space_after = Pt(after)
        style.paragraph_format.line_spacing = 1.15
        style.paragraph_format.keep_with_next = True


def add_header_footer(doc: Document, title: str):
    section = doc.sections[0]
    header = section.header.paragraphs[0]
    header.text = ""
    header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = header.add_run(title)
    set_run_font(run, 9, color=MUTED)
    add_page_number(section.footer.paragraphs[0])


def add_cover(doc: Document, title: str, subtitle: str, version: str, date_text: str):
    for _ in range(5):
        doc.add_paragraph()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(title)
    set_run_font(run, 26, True, TITLE_BLUE, east_asia="黑体")
    p.paragraph_format.space_after = Pt(12)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(subtitle)
    set_run_font(run, 14, False, MUTED, east_asia="宋体")
    p.paragraph_format.space_after = Pt(34)

    table = doc.add_table(rows=5, cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    rows = [
        ("文档类型", "对外解决方案"),
        ("方案版本", version),
        ("编制时间", date_text),
        ("适用对象", "安全运营中心、态势感知平台建设与智能体安全运营场景"),
        ("保密级别", "客户交流材料"),
    ]
    for row, (label, value) in zip(table.rows, rows):
        for cell in row.cells:
            set_cell_margins(cell)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_shading(row.cells[0], LIGHT_BLUE)
        row.cells[0].paragraphs[0].add_run(label)
        row.cells[1].paragraphs[0].add_run(value)
        for idx, cell in enumerate(row.cells):
            for run in cell.paragraphs[0].runs:
                set_run_font(run, 10.5, bold=(idx == 0), color=BLACK)
    doc.add_page_break()


def parse_markdown(text: str):
    blocks = []
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        if line.startswith("```mermaid"):
            code = []
            i += 1
            while i < len(lines) and not lines[i].startswith("```"):
                code.append(lines[i])
                i += 1
            blocks.append(("diagram", code))
        elif line.startswith("|") and i + 1 < len(lines) and lines[i + 1].startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                parts = [part.strip() for part in lines[i].strip().strip("|").split("|")]
                if not all(set(part) <= {"-", ":", " "} for part in parts):
                    rows.append(parts)
                i += 1
            i -= 1
            blocks.append(("table", rows))
        elif line.startswith("#"):
            match = re.match(r"^(#{1,6})\s+(.*)$", line)
            if match:
                blocks.append(("heading", (len(match.group(1)), match.group(2).strip())))
        elif line.startswith("- "):
            blocks.append(("bullet", line[2:].strip()))
        elif line.strip():
            blocks.append(("para", line.strip()))
        i += 1
    return blocks


def add_static_toc(doc: Document, headings):
    p = doc.add_paragraph(style="Heading 1")
    p.add_run("目录")
    intro = doc.add_paragraph("以下目录用于方案阅读导航；正式定稿时可在 Word 中更新为自动页码目录。")
    for run in intro.runs:
        set_run_font(run, 10, color=MUTED)
    for level, title in headings:
        if level > 2:
            continue
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Cm(0.6 if level == 2 else 0)
        p.paragraph_format.space_after = Pt(2)
        run = p.add_run(title)
        set_run_font(run, 10.5 if level == 1 else 10, bold=(level == 1), color=BLACK)
    doc.add_page_break()


def add_table(doc: Document, rows):
    if not rows:
        return
    table = doc.add_table(rows=len(rows), cols=len(rows[0]))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, row in enumerate(rows):
        for j, value in enumerate(row):
            cell = table.cell(i, j)
            set_cell_margins(cell)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            if i == 0:
                set_cell_shading(cell, LIGHT_BLUE)
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            run = p.add_run(value)
            set_run_font(run, 9.5, bold=(i == 0), color=BLACK)
    doc.add_paragraph()


def add_body_paragraph(doc: Document, text: str):
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Pt(24)
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    run = p.add_run(text)
    set_run_font(run, 12, color=BLACK)
    return p


def add_diagram_placeholder(doc: Document, code_lines, figure_no: int, asset_dir: Path | None = None):
    figure_map = {
        1: ("总体架构图", "situational-awareness", "layered"),
        2: ("数据与任务流图", "data-flow", "flow"),
        3: ("联动处置闭环图", "response-loop", "flow"),
        4: ("安全治理闭环图", "governance-loop", "flow"),
    }
    title, template_name, kind = figure_map.get(figure_no, (f"方案图示 {figure_no}", "governance-loop", "flow"))

    if asset_dir and ((kind == "layered" and render_layered) or (kind == "flow" and render_flow)):
        asset_dir.mkdir(parents=True, exist_ok=True)
        image_path = asset_dir / f"figure-{figure_no}.png"
        spec = TEMPLATES.get(template_name) if kind == "layered" else FLOW_TEMPLATES.get(template_name)
        if spec:
            if kind == "layered":
                render_layered(spec, image_path, palette_name="blue", width=1800)
            else:
                render_flow(spec, image_path, palette_name="blue", width=1800)
            doc.add_picture(str(image_path), width=Inches(6.35))
            doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
            cap = doc.add_paragraph()
            cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = cap.add_run(f"图 {figure_no} {title}")
            set_run_font(run, 9, color=MUTED)
            return

    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    cell = table.cell(0, 0)
    set_cell_shading(cell, LIGHT_GRAY)
    set_cell_margins(cell, top=160, bottom=160, start=180, end=180)
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(f"图 {figure_no} {title}")
    set_run_font(run, 11, True, TITLE_BLUE, east_asia="黑体")
    p = cell.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    summary = "；".join(extract_mermaid_nodes(code_lines)[:18])
    run = p.add_run(summary or "请在正式版中替换为按 Mermaid 渲染后的架构图。")
    set_run_font(run, 9.5, color=DARK)
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = cap.add_run(f"图 {figure_no} {title}（由 Markdown Mermaid 图转换生成，定稿时可替换为企业标准制图样式）")
    set_run_font(run, 9, color=MUTED)


def extract_mermaid_nodes(code_lines):
    text = "\n".join(code_lines)
    nodes = re.findall(r"\[([^\[\]]+)\]", text)
    return [node.strip() for node in nodes if node.strip()]


def patch_core_dates(path: Path, date_iso: str | None):
    if not date_iso:
        return
    tmp = path.with_suffix(".tmp.docx")
    with zipfile.ZipFile(path, "r") as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename == "docProps/core.xml":
                xml = data.decode("utf-8")
                created = f'<dcterms:created xsi:type="dcterms:W3CDTF">{date_iso}</dcterms:created>'
                modified = f'<dcterms:modified xsi:type="dcterms:W3CDTF">{date_iso}</dcterms:modified>'
                xml = re.sub(r"<dcterms:created[^>]*>.*?</dcterms:created>", created, xml)
                xml = re.sub(r"<dcterms:modified[^>]*>.*?</dcterms:modified>", modified, xml)
                data = xml.encode("utf-8")
            zout.writestr(item, data)
    tmp.replace(path)


def build_docx(input_path: Path, output_path: Path, title: str, subtitle: str, version: str, date_text: str, core_date: str | None):
    text = input_path.read_text(encoding="utf-8")
    blocks = parse_markdown(text)
    headings = [payload for kind, payload in blocks if kind == "heading" and payload[1] != "目录"]

    doc = Document()
    configure_document(doc)
    add_header_footer(doc, title)
    add_cover(doc, title, subtitle, version, date_text)
    add_static_toc(doc, headings)

    first_h1 = True
    skip_toc = False
    figure_no = 0
    for kind, payload in blocks:
        if kind == "heading":
            level, heading = payload
            if heading == "目录":
                skip_toc = True
                continue
            if skip_toc and re.match(r"^\d+\.", heading):
                skip_toc = False
            if skip_toc:
                continue
            if level == 2:
                if not first_h1:
                    doc.add_page_break()
                first_h1 = False
                p = doc.add_paragraph(style="Heading 1")
            elif level == 3:
                p = doc.add_paragraph(style="Heading 2")
            else:
                p = doc.add_paragraph(style="Heading 3")
            run = p.add_run(heading)
            set_run_font(run, bold=True, east_asia="黑体")
        elif skip_toc:
            continue
        elif kind == "para":
            add_body_paragraph(doc, payload)
        elif kind == "bullet":
            p = doc.add_paragraph(style="List Bullet")
            p.paragraph_format.space_after = Pt(4)
            run = p.add_run(payload)
            set_run_font(run, 12, color=BLACK)
        elif kind == "table":
            add_table(doc, payload)
        elif kind == "diagram":
            figure_no += 1
            asset_dir = output_path.with_suffix("")
            asset_dir = asset_dir.parent / f"{asset_dir.name}-assets"
            add_diagram_placeholder(doc, payload, figure_no, asset_dir=asset_dir)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(output_path)
    patch_core_dates(output_path, core_date)


def main():
    parser = argparse.ArgumentParser(description="将智能体安全产品解决方案 Markdown 母稿生成 Word 文档。")
    parser.add_argument("input", help="输入 Markdown 方案文件路径。")
    parser.add_argument("-o", "--output", help="输出 DOCX 路径。默认与输入文件同名。")
    parser.add_argument("--title", default="智能体安全产品解决方案", help="封面标题。")
    parser.add_argument("--subtitle", default="日志采集、智能分析与联动处置建设方案", help="封面副标题。")
    parser.add_argument("--version", default="V1.0", help="方案版本。")
    parser.add_argument("--date-text", default="2026年4月", help="封面编制时间。")
    parser.add_argument("--core-date", default="2026-04-18T09:00:00Z", help="写入 docx 元数据的创建/修改时间；传空字符串则不处理。")
    args = parser.parse_args()

    input_path = Path(args.input)
    output_path = Path(args.output) if args.output else input_path.with_suffix(".docx")
    build_docx(
        input_path=input_path,
        output_path=output_path,
        title=args.title,
        subtitle=args.subtitle,
        version=args.version,
        date_text=args.date_text,
        core_date=args.core_date or None,
    )
    print(f"Word 文档已生成：{output_path}")


if __name__ == "__main__":
    main()
