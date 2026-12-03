"""Сборка отчёта, дневника и индивидуального задания в DOCX и PDF.

Запуск из корня проекта:
    python docs/build_documents.py

Для смены адреса репозитория перед сборкой можно задать переменную окружения:
    set REPO_URL=https://github.com/your-account/your-repo
"""

from __future__ import annotations

import sys
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import (
    WD_ALIGN_PARAGRAPH,
    WD_LINE_SPACING,
    WD_TAB_ALIGNMENT,
    WD_TAB_LEADER,
)
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Mm, Pt
from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    Image as RLImage,
    KeepTogether,
    NextPageTemplate,
    PageBreak,
    PageTemplate,
    Paragraph,
    Preformatted,
    Spacer,
    Table,
    TableStyle,
)

from docs import report_content
from docs.assignment_content import (
    ASSIGNMENT_FIELDS,
    ASSIGNMENT_FOOTER,
    ASSIGNMENT_GOAL,
    ASSIGNMENT_TASKS,
    ASSIGNMENT_TITLE,
    DELIVERABLES,
    VARIANT_REQUIREMENTS,
)
from docs.diary_content import DIARY_NOTE, DIARY_ROWS
from docs.report_settings import (
    CITY,
    COURSE,
    DATE_END,
    DATE_START,
    GROUP,
    ORGANIZATION,
    ORGANIZATION_SHORT,
    PRACTICE_CODE,
    PRACTICE_TYPE,
    REPO_URL,
    SPECIALTY,
    STUDENT_FULL,
    STUDENT_GENITIVE,
    SUPERVISOR_COLLEGE,
    SUPERVISOR_ORGANIZATION,
    YEAR,
)

DOCS = Path(__file__).resolve().parent
IMAGES = DOCS / "images"
SCREENSHOTS = DOCS / "screenshots"

REPORT_DOCX = DOCS / "УП.01 - Иванов И - отчет.docx"
REPORT_PDF = DOCS / "УП.01 - Иванов И - отчет.pdf"
ASSIGNMENT_DOCX = DOCS / "УП.01 - Иванов И - задание.docx"
ASSIGNMENT_PDF = DOCS / "УП.01 - Иванов И - задание.pdf"
DIARY_DOCX = DOCS / "УП.01 - Иванов И - дневник.docx"
DIARY_PDF = DOCS / "УП.01 - Иванов И - дневник.pdf"

EXPECTED_TOC: list[tuple[int, str]] = [
    (1, ASSIGNMENT_TITLE),
    (1, "ДНЕВНИК ПРОХОЖДЕНИЯ ПРАКТИКИ"),
    (1, "ВВЕДЕНИЕ"),
]
for section in report_content.SECTIONS:
    EXPECTED_TOC.append((1, section["title"]))
    for subsection in section["subsections"]:
        EXPECTED_TOC.append((2, subsection["title"]))
EXPECTED_TOC.extend(
    [
        (1, "ЗАКЛЮЧЕНИЕ"),
        (1, "СПИСОК ИСТОЧНИКОВ"),
        (1, "ПРИЛОЖЕНИЕ 1 — ССЫЛКА НА РЕПОЗИТОРИЙ И QR-КОД"),
        (1, "ПРИЛОЖЕНИЕ 2 — ДОПОЛНИТЕЛЬНЫЕ СКРИНШОТЫ ИНТЕРФЕЙСА"),
        (1, "ПРИЛОЖЕНИЕ 3 — РЕЗУЛЬТАТЫ АВТОМАТИЧЕСКИХ ТЕСТОВ"),
    ]
)


# ---------------------------------------------------------------------------
# Общие данные для титульных листов
# ---------------------------------------------------------------------------
def title_lines(kind: str) -> list[tuple[str, int, bool]]:
    """Возвращает строки титульного листа: текст, размер, полужирный."""
    organization = [
        ("Частное учреждение профессионального образования", 14, False),
        ("«Высшая школа предпринимательства»", 14, False),
        ("(ЧУПО «ВШП»)", 14, False),
        ("", 14, False),
    ]
    if kind == "report":
        main = [
            ("ОТЧЕТ ПО ПРАКТИКЕ", 16, True),
            ("по учебной практике УП.01", 14, False),
            ("профессионального модуля ПМ.01", 14, False),
            ("«Разработка модулей программного обеспечения»", 14, False),
            ("", 14, False),
            ("на тему: «Система учёта успеваемости студентов»", 14, False),
        ]
    else:
        main = [
            ("ДНЕВНИК ПРОХОЖДЕНИЯ ПРАКТИКИ", 16, True),
            ("по учебной практике УП.01", 14, False),
        ]
    details = [
        ("", 14, False),
        ("Специальность: 09.02.07", 14, False),
        ("«Информационные системы и программирование»", 14, False),
        ("", 14, False),
        (f"Студента {COURSE} курса очной формы обучения", 14, False),
        (STUDENT_GENITIVE, 14, False),
        ("", 14, False),
        ("Место прохождения практики:", 14, False),
        (ORGANIZATION, 14, False),
        ("", 14, False),
        (f"Срок практики: с {DATE_START} по {DATE_END}", 14, False),
        ("", 14, False),
        ("Руководители практики:", 14, False),
        (f"от организации: {SUPERVISOR_ORGANIZATION} / ________________ /", 14, False),
        (f"от колледжа: {SUPERVISOR_COLLEGE} / ________________ /", 14, False),
        ("", 14, False),
        ("Итоговая оценка по практике: ____________________________", 14, False),
    ]
    return organization + main + details


def diary_title_lines() -> list[tuple[str, int, bool]]:
    lines = title_lines("diary")
    # В дневнике оценка не проставляется, поэтому последнюю строку убираем.
    return [line for line in lines if not line[0].startswith("Итоговая оценка")]


# ---------------------------------------------------------------------------
# DOCX
# ---------------------------------------------------------------------------
def set_run_font(
    run,
    name: str = "Times New Roman",
    size: float = 14,
    bold: bool | None = None,
) -> None:
    run.font.name = name
    run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    for attribute in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(attribute), name)


def add_field(paragraph, instruction: str) -> None:
    run = paragraph.add_run()
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = instruction
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.append(begin)
    run._r.append(instr)
    run._r.append(end)
    set_run_font(run, size=12)


def configure_docx(document: Document, hide_first_page_number: bool) -> None:
    section = document.sections[0]
    section.page_width = Mm(210)
    section.page_height = Mm(297)
    section.left_margin = Mm(25)
    section.right_margin = Mm(10)
    section.top_margin = Mm(20)
    section.bottom_margin = Mm(20)
    section.header_distance = Mm(10)
    section.footer_distance = Mm(10)
    section.different_first_page_header_footer = hide_first_page_number

    normal = document.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(14)
    normal.paragraph_format.line_spacing = 1.5
    normal.paragraph_format.space_before = Pt(0)
    normal.paragraph_format.space_after = Pt(0)
    normal.paragraph_format.first_line_indent = Mm(12.5)
    normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    rpr = normal.element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    for attribute in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(attribute), "Times New Roman")

    footer = section.footer
    footer.is_linked_to_previous = False
    footer_paragraph = footer.paragraphs[0]
    footer_paragraph.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    footer_paragraph.paragraph_format.first_line_indent = Mm(0)
    footer_paragraph.paragraph_format.space_after = Pt(0)
    add_field(footer_paragraph, "PAGE")

    if hide_first_page_number:
        first_footer = section.first_page_footer
        first_footer.is_linked_to_previous = False
        first_footer.paragraphs[0].text = ""

    sect_pr = section._sectPr
    for tag in ("w:autoHyphenation", "w:hyphenationZone"):
        existing = sect_pr.find(qn(tag))
        if existing is not None:
            sect_pr.remove(existing)
    hyphenation = OxmlElement("w:autoHyphenation")
    hyphenation.set(qn("w:val"), "true")
    hyphenation_zone = OxmlElement("w:hyphenationZone")
    hyphenation_zone.set(qn("w:val"), "425")
    doc_grid = sect_pr.find(qn("w:docGrid"))
    if doc_grid is not None:
        doc_grid.addprevious(hyphenation)
        doc_grid.addprevious(hyphenation_zone)
    else:
        sect_pr.append(hyphenation)
        sect_pr.append(hyphenation_zone)


def add_paragraph(
    document: Document,
    text: str = "",
    *,
    size: float = 14,
    bold: bool = False,
    align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    font: str = "Times New Roman",
    first_indent: bool = True,
    space_before: float = 0,
    space_after: float = 0,
    line_spacing: float = 1.5,
    keep_with_next: bool = False,
    page_break_before: bool = False,
    left_indent: float = 0,
):
    paragraph = document.add_paragraph()
    paragraph.alignment = align
    paragraph.paragraph_format.first_line_indent = (
        Mm(12.5) if first_indent else Mm(0)
    )
    paragraph.paragraph_format.left_indent = Mm(left_indent)
    paragraph.paragraph_format.space_before = Pt(space_before)
    paragraph.paragraph_format.space_after = Pt(space_after)
    paragraph.paragraph_format.line_spacing = line_spacing
    paragraph.paragraph_format.keep_with_next = keep_with_next
    paragraph.paragraph_format.page_break_before = page_break_before
    if text:
        run = paragraph.add_run(text)
        set_run_font(run, name=font, size=size, bold=bold)
    return paragraph


def add_centered_line(
    document: Document,
    text: str,
    *,
    size: float = 14,
    bold: bool = False,
    space_before: float = 0,
    space_after: float = 0,
) -> None:
    add_paragraph(
        document,
        text,
        size=size,
        bold=bold,
        align=WD_ALIGN_PARAGRAPH.CENTER,
        first_indent=False,
        space_before=space_before,
        space_after=space_after,
    )


def add_heading_docx(
    document: Document,
    text: str,
    *,
    level: int = 1,
    page_break_before: bool = False,
) -> None:
    if level == 1:
        add_paragraph(
            document,
            text,
            size=16,
            bold=True,
            align=WD_ALIGN_PARAGRAPH.CENTER,
            first_indent=False,
            space_before=0,
            space_after=12,
            keep_with_next=True,
            page_break_before=page_break_before,
        )
    else:
        add_paragraph(
            document,
            text,
            size=14,
            bold=True,
            align=WD_ALIGN_PARAGRAPH.LEFT,
            first_indent=False,
            space_before=12,
            space_after=6,
            keep_with_next=True,
            page_break_before=page_break_before,
        )


def add_docx_title_page(document: Document, kind: str) -> None:
    lines = diary_title_lines() if kind == "diary" else title_lines(kind)
    for text, size, bold in lines:
        add_centered_line(
            document,
            text,
            size=size,
            bold=bold,
            space_before=8 if bold else 0,
            space_after=2 if text == "" else 0,
        )
    add_centered_line(
        document,
        f"{CITY}, {YEAR}",
        size=14,
        space_before=34,
    )


def set_cell_shading(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shading = OxmlElement("w:shd")
    shading.set(qn("w:fill"), fill)
    tc_pr.append(shading)


def set_repeat_table_header(row) -> None:
    tr_pr = row._tr.get_or_add_trPr()
    header = OxmlElement("w:tblHeader")
    header.set(qn("w:val"), "true")
    tr_pr.append(header)


def set_row_cant_split(row) -> None:
    tr_pr = row._tr.get_or_add_trPr()
    cant_split = OxmlElement("w:cantSplit")
    tr_pr.append(cant_split)


def add_docx_table(
    document: Document,
    caption: str,
    headers: list[str],
    rows: list[list[str]],
    widths: list[float],
    font_size: float = 9,
) -> None:
    if caption:
        add_paragraph(
            document,
            caption,
            size=12,
            align=WD_ALIGN_PARAGRAPH.CENTER,
            first_indent=False,
            space_before=6,
            space_after=4,
            line_spacing=1.0,
            keep_with_next=True,
        )
    table = document.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    table.allow_autofit = False
    for index, width in enumerate(widths):
        table.columns[index].width = Cm(width)

    header_row = table.rows[0]
    set_repeat_table_header(header_row)
    set_row_cant_split(header_row)
    for index, header in enumerate(headers):
        cell = header_row.cells[index]
        cell.width = Cm(widths[index])
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        cell.text = ""
        paragraph = cell.paragraphs[0]
        paragraph.alignment = (
            WD_ALIGN_PARAGRAPH.CENTER
            if index in {0} or len(header) < 16
            else WD_ALIGN_PARAGRAPH.LEFT
        )
        paragraph.paragraph_format.first_line_indent = Mm(0)
        paragraph.paragraph_format.space_after = Pt(0)
        paragraph.paragraph_format.line_spacing = 1.0
        run = paragraph.add_run(header)
        set_run_font(run, size=font_size, bold=True)
        set_cell_shading(cell, "DCE7F3")

    for row_values in rows:
        row = table.add_row()
        set_row_cant_split(row)
        for index, value in enumerate(row_values):
            cell = row.cells[index]
            cell.width = Cm(widths[index])
            cell.vertical_alignment = WD_ALIGN_VERTICAL.TOP
            cell.text = ""
            paragraph = cell.paragraphs[0]
            paragraph.alignment = (
                WD_ALIGN_PARAGRAPH.CENTER
                if index in {0}
                else WD_ALIGN_PARAGRAPH.LEFT
            )
            paragraph.paragraph_format.first_line_indent = Mm(0)
            paragraph.paragraph_format.space_after = Pt(0)
            paragraph.paragraph_format.line_spacing = 1.0
            run = paragraph.add_run(str(value))
            set_run_font(run, size=font_size)


def add_docx_figure(document: Document, path: Path, caption: str, width: float) -> None:
    document.add_picture(str(path), width=Cm(width))
    picture_paragraph = document.paragraphs[-1]
    picture_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    picture_paragraph.paragraph_format.first_line_indent = Mm(0)
    picture_paragraph.paragraph_format.space_before = Pt(6)
    picture_paragraph.paragraph_format.space_after = Pt(2)
    add_paragraph(
        document,
        caption,
        size=12,
        align=WD_ALIGN_PARAGRAPH.CENTER,
        first_indent=False,
        space_before=0,
        space_after=10,
        line_spacing=1.0,
    )


def add_docx_code(
    document: Document,
    text: str,
    caption: str,
    font_size: float,
) -> None:
    add_paragraph(
        document,
        caption,
        size=12,
        align=WD_ALIGN_PARAGRAPH.CENTER,
        first_indent=False,
        space_before=6,
        space_after=3,
        line_spacing=1.0,
        keep_with_next=True,
    )
    paragraph = document.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
    paragraph.paragraph_format.first_line_indent = Mm(0)
    paragraph.paragraph_format.left_indent = Mm(0)
    paragraph.paragraph_format.space_before = Pt(0)
    paragraph.paragraph_format.space_after = Pt(8)
    paragraph.paragraph_format.line_spacing = 1.0
    effective_size = 9 if caption.startswith("Листинг 7") else 12
    lines = text.splitlines()
    for index, line in enumerate(lines):
        if index:
            paragraph.add_run().add_break()
        run = paragraph.add_run(line if line else " ")
        set_run_font(run, name="Courier New", size=effective_size)


def add_docx_blocks(document: Document, blocks: list[dict]) -> None:
    for block in blocks:
        block_type = block["type"]
        if block_type == "p":
            add_paragraph(document, block["text"])
        elif block_type == "bullets":
            for item in block["items"]:
                paragraph = add_paragraph(
                    document,
                    "• " + item,
                    first_indent=False,
                    left_indent=12.5,
                )
                paragraph.paragraph_format.first_line_indent = Mm(-5)
        elif block_type == "table":
            add_docx_table(
                document,
                block["caption"],
                block["headers"],
                block["rows"],
                block["widths"],
                block["font_size"],
            )
        elif block_type == "figure":
            add_docx_figure(
                document,
                Path(block["path"]),
                block["caption"],
                block["width"],
            )
        elif block_type == "code":
            add_docx_code(
                document,
                block["text"],
                block["caption"],
                block["font_size"],
            )
        else:
            raise ValueError(f"Неизвестный тип блока: {block_type}")


def add_docx_assignment(document: Document) -> None:
    add_centered_line(
        document,
        "Частное учреждение профессионального образования",
        size=12,
    )
    add_centered_line(document, "«Высшая школа предпринимательства»", size=12)
    add_centered_line(document, "(ЧУПО «ВШП»)", size=12)
    add_centered_line(document, "", size=12, space_after=6)
    add_heading_docx(document, ASSIGNMENT_TITLE, level=1)

    for label, value in ASSIGNMENT_FIELDS:
        paragraph = add_paragraph(
            document,
            "",
            first_indent=False,
            align=WD_ALIGN_PARAGRAPH.LEFT,
            space_after=4,
        )
        run = paragraph.add_run(f"{label}: ")
        set_run_font(run, size=14, bold=True)
        run = paragraph.add_run(value)
        set_run_font(run, size=14)

    add_heading_docx(document, "Цель индивидуального задания", level=2)
    add_paragraph(document, ASSIGNMENT_GOAL)

    add_heading_docx(document, "Содержание индивидуального задания", level=2)
    for number, task in enumerate(ASSIGNMENT_TASKS, start=1):
        add_paragraph(
            document,
            f"{number}. {task}",
            first_indent=False,
            left_indent=8,
        )

    add_heading_docx(
        document,
        "Специальные функциональные требования по варианту 2",
        level=2,
    )
    for item in VARIANT_REQUIREMENTS:
        paragraph = add_paragraph(
            document,
            "• " + item,
            first_indent=False,
            left_indent=12.5,
        )
        paragraph.paragraph_format.first_line_indent = Mm(-5)

    add_heading_docx(
        document,
        "Перечень материалов, представляемых по итогам практики",
        level=2,
    )
    for item in DELIVERABLES:
        paragraph = add_paragraph(
            document,
            "• " + item,
            first_indent=False,
            left_indent=12.5,
        )
        paragraph.paragraph_format.first_line_indent = Mm(-5)

    add_paragraph(document, "", first_indent=False, space_before=14)
    add_paragraph(
        document,
        "Задание выдано «___» ____________ 2026 г.",
        first_indent=False,
    )
    add_paragraph(
        document,
        f"Руководитель практики: {SUPERVISOR_COLLEGE} / ________________ /",
        first_indent=False,
    )
    add_paragraph(
        document,
        f"Обучающийся: {STUDENT_FULL} / ________________ /",
        first_indent=False,
    )
    add_paragraph(document, ASSIGNMENT_FOOTER, first_indent=False, size=12)


def add_docx_diary(document: Document) -> None:
    add_docx_title_page(document, "diary")
    document.add_page_break()
    add_centered_line(document, "Содержание дневника", size=16, bold=True)
    add_paragraph(
        document,
        "Результат деятельности — формирование у студентов первоначальных "
        "практических профессиональных умений в рамках модулей ОПОП СПО "
        "по основным видам профессиональной деятельности.",
        first_indent=False,
        space_before=6,
        space_after=8,
    )
    add_docx_table(
        document,
        "",
        [
            "Дата",
            "Направление деятельности",
            "Содержание деятельности",
            "Достижение результатов (знает, умеет)",
            "Часы",
            "Подпись",
        ],
        [
            [
                row["date"],
                row["direction"],
                row["content"],
                row["result"],
                str(row["hours"]),
                "",
            ]
            for row in DIARY_ROWS
        ],
        [1.6, 3.0, 6.2, 4.0, 1.0, 1.7],
        font_size=8.5,
    )
    add_paragraph(
        document,
        DIARY_NOTE,
        size=12,
        first_indent=False,
        space_before=8,
        space_after=10,
    )
    add_paragraph(
        document,
        "Руководитель практики: ______________________________________________",
        first_indent=False,
        space_before=12,
    )
    add_paragraph(
        document,
        "(подпись, Ф.И.О., должность, название организации)",
        size=10,
        first_indent=False,
        align=WD_ALIGN_PARAGRAPH.CENTER,
    )


def add_docx_toc(
    document: Document,
    entries: list[tuple[int, str, int | None]],
) -> None:
    add_centered_line(document, "СОДЕРЖАНИЕ", size=16, bold=True, space_after=10)
    for level, text, page in entries:
        paragraph = document.add_paragraph()
        paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
        paragraph.paragraph_format.first_line_indent = Mm(0)
        paragraph.paragraph_format.left_indent = Mm(8 if level == 2 else 0)
        paragraph.paragraph_format.line_spacing = 1.5
        paragraph.paragraph_format.space_after = Pt(0)
        paragraph.paragraph_format.tab_stops.add_tab_stop(
            Mm(175),
            WD_TAB_ALIGNMENT.RIGHT,
            WD_TAB_LEADER.DOTS,
        )
        run = paragraph.add_run(text)
        set_run_font(run, size=14)
        run = paragraph.add_run("\t" + (str(page) if page is not None else ""))
        set_run_font(run, size=14)


def build_docx_report(toc_pages: dict[str, int]) -> Path:
    document = Document()
    configure_docx(document, hide_first_page_number=True)
    add_docx_title_page(document, "report")
    document.add_page_break()
    add_docx_assignment(document)
    document.add_page_break()
    add_docx_diary(document)
    document.add_page_break()

    toc_entries = [
        (level, text, toc_pages.get(text)) for level, text in EXPECTED_TOC
    ]
    add_docx_toc(document, toc_entries)
    document.add_page_break()

    add_heading_docx(document, "ВВЕДЕНИЕ", level=1)
    add_docx_blocks(document, report_content.INTRO)

    for section_index, section in enumerate(report_content.SECTIONS):
        add_heading_docx(
            document,
            section["title"],
            level=1,
            page_break_before=True,
        )
        for subsection in section["subsections"]:
            add_heading_docx(document, subsection["title"], level=2)
            add_docx_blocks(document, subsection["blocks"])

    add_heading_docx(
        document,
        "ЗАКЛЮЧЕНИЕ",
        level=1,
        page_break_before=True,
    )
    add_docx_blocks(document, report_content.CONCLUSION)

    add_heading_docx(
        document,
        "СПИСОК ИСТОЧНИКОВ",
        level=1,
        page_break_before=True,
    )
    for number, source in enumerate(report_content.SOURCES, start=1):
        add_paragraph(
            document,
            f"{number}. {source}",
            first_indent=False,
            align=WD_ALIGN_PARAGRAPH.JUSTIFY,
        )

    add_heading_docx(
        document,
        "ПРИЛОЖЕНИЕ 1 — ССЫЛКА НА РЕПОЗИТОРИЙ И QR-КОД",
        level=1,
        page_break_before=True,
    )
    add_paragraph(
        document,
        "Ссылка на репозиторий проекта:",
        first_indent=False,
        space_after=4,
    )
    add_paragraph(
        document,
        REPO_URL,
        font="Courier New",
        size=12,
        first_indent=False,
        align=WD_ALIGN_PARAGRAPH.CENTER,
        space_after=10,
    )
    add_docx_figure(
        document,
        IMAGES / "repo_qr.png",
        "Рисунок 9 — QR-код для перехода в репозиторий",
        7.0,
    )
    add_docx_table(
        document,
        "Таблица 9 — Сведения о репозитории",
        ["Параметр", "Значение"],
        [
            ["Тема проекта", "Система учёта успеваемости студентов"],
            ["Автор", STUDENT_FULL],
            ["Учебная группа", GROUP],
            ["Технологии", "Python 3, Tkinter, SQLite, pytest, Git"],
            ["Ссылка", REPO_URL],
        ],
        [4.0, 13.2],
        font_size=9,
    )
    add_paragraph(
        document,
        "Для перехода к репозиторию достаточно навести камеру телефона "
        "на QR-код или открыть ссылку в браузере. Репозиторий содержит "
        "исходный код, автоматические тесты, README.md и материалы отчёта. "
        "Сведения о репозитории приведены в таблице 9, QR-код — на рисунке 9.",
        first_indent=False,
        space_before=10,
    )

    add_heading_docx(
        document,
        "ПРИЛОЖЕНИЕ 2 — ДОПОЛНИТЕЛЬНЫЕ СКРИНШОТЫ ИНТЕРФЕЙСА",
        level=1,
        page_break_before=True,
    )
    add_docx_figure(
        document,
        SCREENSHOTS / "02_disciplines.png",
        "Рисунок 10 — Вкладка «Дисциплины»",
        16.0,
    )
    add_docx_figure(
        document,
        SCREENSHOTS / "07_reports.png",
        "Рисунок 11 — Сводный аналитический отчёт",
        16.0,
    )

    add_heading_docx(
        document,
        "ПРИЛОЖЕНИЕ 3 — РЕЗУЛЬТАТЫ АВТОМАТИЧЕСКИХ ТЕСТОВ",
        level=1,
        page_break_before=True,
    )
    add_paragraph(
        document,
        "Полный вывод автоматических тестов приведён в листинге 7.",
        first_indent=False,
        space_after=4,
    )
    pytest_text = (DOCS / "pytest_output.txt").read_text(encoding="utf-8")
    add_docx_code(
        document,
        pytest_text,
        "Листинг 7 — Полный вывод pytest",
        9,
    )

    document.save(REPORT_DOCX)
    return REPORT_DOCX


def build_docx_assignment() -> Path:
    document = Document()
    configure_docx(document, hide_first_page_number=False)
    add_docx_assignment(document)
    document.save(ASSIGNMENT_DOCX)
    return ASSIGNMENT_DOCX


def build_docx_diary() -> Path:
    document = Document()
    configure_docx(document, hide_first_page_number=True)
    add_docx_diary(document)
    document.save(DIARY_DOCX)
    return DIARY_DOCX


# ---------------------------------------------------------------------------
# PDF
# ---------------------------------------------------------------------------
FONT_DIR = Path(r"C:\Windows\Fonts")
pdfmetrics.registerFont(TTFont("TimesNewRoman", str(FONT_DIR / "times.ttf")))
pdfmetrics.registerFont(TTFont("TimesNewRoman-Bold", str(FONT_DIR / "timesbd.ttf")))
pdfmetrics.registerFont(TTFont("TimesNewRoman-Italic", str(FONT_DIR / "timesi.ttf")))
pdfmetrics.registerFont(
    TTFont("TimesNewRoman-BoldItalic", str(FONT_DIR / "timesbi.ttf"))
)
pdfmetrics.registerFontFamily(
    "TimesNewRoman",
    normal="TimesNewRoman",
    bold="TimesNewRoman-Bold",
    italic="TimesNewRoman-Italic",
    boldItalic="TimesNewRoman-BoldItalic",
)
pdfmetrics.registerFont(TTFont("CourierNew", str(FONT_DIR / "cour.ttf")))
pdfmetrics.registerFont(TTFont("CourierNew-Bold", str(FONT_DIR / "courbd.ttf")))
pdfmetrics.registerFontFamily(
    "CourierNew",
    normal="CourierNew",
    bold="CourierNew-Bold",
    italic="CourierNew",
    boldItalic="CourierNew-Bold",
)

BODY = ParagraphStyle(
    "Body",
    fontName="TimesNewRoman",
    fontSize=14,
    leading=21,
    alignment=TA_JUSTIFY,
    firstLineIndent=12.5 * mm,
    spaceBefore=0,
    spaceAfter=0,
    hyphenationLang="ru_RU",
    embeddedHyphenation=1,
)
BODY_NO_INDENT = ParagraphStyle(
    "BodyNoIndent",
    parent=BODY,
    firstLineIndent=0,
)
BULLET = ParagraphStyle(
    "Bullet",
    parent=BODY,
    firstLineIndent=0,
    leftIndent=18 * mm,
    bulletIndent=10 * mm,
    spaceAfter=0,
)
HEAD1 = ParagraphStyle(
    "Heading1",
    fontName="TimesNewRoman-Bold",
    fontSize=16,
    leading=21,
    alignment=TA_CENTER,
    spaceBefore=0,
    spaceAfter=14,
    keepWithNext=1,
)
HEAD1_PLAIN = ParagraphStyle(
    "Heading1Plain",
    parent=HEAD1,
    keepWithNext=1,
)
HEAD2 = ParagraphStyle(
    "Heading2",
    fontName="TimesNewRoman-Bold",
    fontSize=14,
    leading=21,
    alignment=TA_LEFT,
    spaceBefore=12,
    spaceAfter=6,
    keepWithNext=1,
)
CAPTION = ParagraphStyle(
    "Caption",
    fontName="TimesNewRoman",
    fontSize=12,
    leading=15,
    alignment=TA_CENTER,
    spaceBefore=4,
    spaceAfter=8,
    keepWithNext=1,
)
TABLE_CELL = ParagraphStyle(
    "TableCell",
    fontName="TimesNewRoman",
    fontSize=9,
    leading=11,
    alignment=TA_LEFT,
    firstLineIndent=0,
    hyphenationLang="ru_RU",
)
TABLE_HEADER = ParagraphStyle(
    "TableHeader",
    parent=TABLE_CELL,
    fontName="TimesNewRoman-Bold",
    alignment=TA_CENTER,
)
TOC_LEVEL1 = ParagraphStyle(
    "TOCLevel1",
    fontName="TimesNewRoman",
    fontSize=14,
    leading=21,
    alignment=TA_LEFT,
    firstLineIndent=0,
)
TOC_LEVEL2 = ParagraphStyle(
    "TOCLevel2",
    parent=TOC_LEVEL1,
    leftIndent=8 * mm,
)
TOC_PAGE = ParagraphStyle(
    "TOCPage",
    parent=TOC_LEVEL1,
    alignment=TA_RIGHT,
)


class HeadingParagraph(Paragraph):
    def __init__(self, text: str, style: ParagraphStyle, level: int) -> None:
        super().__init__(escape(text), style)
        self.toc_text = text
        self.toc_level = level


def pdf_heading(text: str, level: int) -> HeadingParagraph:
    return HeadingParagraph(text, HEAD1 if level == 1 else HEAD2, level)


def pdf_paragraph(text: str, style: ParagraphStyle = BODY) -> Paragraph:
    return Paragraph(escape(text), style)


def pdf_bullets(items: list[str]) -> list[Paragraph]:
    return [
        Paragraph(escape(item), BULLET, bulletText="•") for item in items
    ]


def pdf_table(
    caption: str,
    headers: list[str],
    rows: list[list[str]],
    widths: list[float],
    font_size: float,
) -> list:
    cell_style = ParagraphStyle(
        "TableCellDynamic",
        parent=TABLE_CELL,
        fontSize=font_size,
        leading=font_size * 1.22,
    )
    header_style = ParagraphStyle(
        "TableHeaderDynamic",
        parent=TABLE_HEADER,
        fontSize=font_size,
        leading=font_size * 1.22,
    )
    data = [
        [Paragraph(escape(header), header_style) for header in headers]
    ]
    for row in rows:
        data.append(
            [
                Paragraph(escape(str(value)).replace("\n", "<br/>"), cell_style)
                for value in row
            ]
        )
    table = Table(
        data,
        colWidths=[width * 10 * mm for width in widths],
        repeatRows=1,
    )
    table.setStyle(
        TableStyle(
            [
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#8aa4bf")),
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#dce7f3")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 3),
                ("RIGHTPADDING", (0, 0), (-1, -1), 3),
                ("TOPPADDING", (0, 0), (-1, -1), 2),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
            ]
        )
    )
    result = []
    if caption:
        result.append(Paragraph(escape(caption), CAPTION))
    result.extend([table, Spacer(1, 6)])
    return result


def pdf_figure(path: Path, caption: str, width_cm: float) -> list:
    with PILImage.open(path) as image:
        source_width, source_height = image.size
    width = width_cm * 10 * mm
    height = width * source_height / source_width
    max_height = 115 * mm
    if height > max_height:
        height = max_height
        width = height * source_width / source_height
    return [
        Spacer(1, 4),
        RLImage(str(path), width=width, height=height),
        Paragraph(escape(caption), CAPTION),
    ]


def pdf_code(text: str, caption: str, font_size: float) -> list:
    effective_size = min(font_size, 8.2)
    code_style = ParagraphStyle(
        "CodeDynamic",
        fontName="CourierNew",
        fontSize=effective_size,
        leading=effective_size * 1.18,
        alignment=TA_LEFT,
        firstLineIndent=0,
        spaceBefore=0,
        spaceAfter=0,
    )
    return [
        Paragraph(escape(caption), CAPTION),
        Preformatted(text, code_style),
        Spacer(1, 8),
    ]


def pdf_blocks(blocks: list[dict]) -> list:
    result = []
    for block in blocks:
        block_type = block["type"]
        if block_type == "p":
            result.append(pdf_paragraph(block["text"]))
        elif block_type == "bullets":
            result.extend(pdf_bullets(block["items"]))
        elif block_type == "table":
            result.extend(
                pdf_table(
                    block["caption"],
                    block["headers"],
                    block["rows"],
                    block["widths"],
                    block["font_size"],
                )
            )
        elif block_type == "figure":
            result.extend(
                pdf_figure(
                    Path(block["path"]),
                    block["caption"],
                    block["width"],
                )
            )
        elif block_type == "code":
            result.extend(
                pdf_code(
                    block["text"],
                    block["caption"],
                    block["font_size"],
                )
            )
        else:
            raise ValueError(f"Неизвестный тип блока: {block_type}")
    return result


def pdf_title_lines(kind: str) -> list[tuple[str, int, bool]]:
    return diary_title_lines() if kind == "diary" else title_lines(kind)


def draw_title_page(canvas, doc, kind: str = "report") -> None:
    canvas.saveState()
    lines = pdf_title_lines(kind)
    y = A4[1] - 20 * mm
    center = A4[0] / 2
    for text, size, bold in lines:
        if text:
            canvas.setFont(
                "TimesNewRoman-Bold" if bold else "TimesNewRoman",
                size,
            )
            canvas.drawCentredString(center, y, text)
            y -= 21 if not bold else 24
        else:
            y -= 9
    canvas.setFont("TimesNewRoman", 14)
    canvas.drawCentredString(center, 28 * mm, f"{CITY}, {YEAR}")
    canvas.restoreState()


def draw_footer(canvas, doc) -> None:
    canvas.saveState()
    canvas.setFont("TimesNewRoman", 12)
    canvas.drawRightString(A4[0] - 10 * mm, 12 * mm, str(doc.page))
    canvas.restoreState()


class ReportDocTemplate(BaseDocTemplate):
    def __init__(self, filename: str, title_kind: str) -> None:
        super().__init__(
            filename,
            pagesize=A4,
            leftMargin=25 * mm,
            rightMargin=10 * mm,
            topMargin=20 * mm,
            bottomMargin=20 * mm,
            title="Отчёт по учебной практике УП.01",
            author=STUDENT_FULL,
        )
        frame = Frame(
            self.leftMargin,
            self.bottomMargin,
            self.width,
            self.height,
            id="body",
            leftPadding=0,
            rightPadding=0,
            topPadding=0,
            bottomPadding=0,
        )
        title_frame = Frame(
            self.leftMargin,
            self.bottomMargin,
            self.width,
            self.height,
            id="title",
            leftPadding=0,
            rightPadding=0,
            topPadding=0,
            bottomPadding=0,
        )
        self.toc_entries: list[tuple[int, str, int]] = []
        self.addPageTemplates(
            [
                PageTemplate(
                    id="Title",
                    frames=[title_frame],
                    onPage=lambda canvas, doc: draw_title_page(
                        canvas, doc, title_kind
                    ),
                ),
                PageTemplate(id="Body", frames=[frame], onPage=draw_footer),
            ]
        )

    def afterFlowable(self, flowable) -> None:
        if isinstance(flowable, HeadingParagraph):
            self.toc_entries.append(
                (flowable.toc_level, flowable.toc_text, self.page)
            )


class BodyDocTemplate(BaseDocTemplate):
    def __init__(self, filename: str) -> None:
        super().__init__(
            filename,
            pagesize=A4,
            leftMargin=25 * mm,
            rightMargin=10 * mm,
            topMargin=20 * mm,
            bottomMargin=20 * mm,
            title="Индивидуальное задание по учебной практике УП.01",
            author=STUDENT_FULL,
        )
        frame = Frame(
            self.leftMargin,
            self.bottomMargin,
            self.width,
            self.height,
            id="body",
            leftPadding=0,
            rightPadding=0,
            topPadding=0,
            bottomPadding=0,
        )
        self.addPageTemplates(
            [PageTemplate(id="Body", frames=[frame], onPage=draw_footer)]
        )


def pdf_assignment_body() -> list:
    story: list = [
        pdf_paragraph(
            "Частное учреждение профессионального образования",
            ParagraphStyle(
                "Tmp1",
                parent=BODY_NO_INDENT,
                alignment=TA_CENTER,
                fontSize=12,
                leading=15,
            ),
        ),
        pdf_paragraph(
            "«Высшая школа предпринимательства»",
            ParagraphStyle(
                "Tmp2",
                parent=BODY_NO_INDENT,
                alignment=TA_CENTER,
                fontSize=12,
                leading=15,
            ),
        ),
        pdf_paragraph(
            "(ЧУПО «ВШП»)",
            ParagraphStyle(
                "Tmp3",
                parent=BODY_NO_INDENT,
                alignment=TA_CENTER,
                fontSize=12,
                leading=15,
            ),
        ),
        Spacer(1, 8),
        pdf_heading(ASSIGNMENT_TITLE, 1),
    ]
    for label, value in ASSIGNMENT_FIELDS:
        story.append(
            Paragraph(
                f"<b>{escape(label)}:</b> {escape(value)}",
                BODY_NO_INDENT,
            )
        )
    story.append(pdf_heading("Цель индивидуального задания", 2))
    story.append(pdf_paragraph(ASSIGNMENT_GOAL))
    story.append(pdf_heading("Содержание индивидуального задания", 2))
    for number, task in enumerate(ASSIGNMENT_TASKS, start=1):
        story.append(pdf_paragraph(f"{number}. {task}", BODY_NO_INDENT))
    story.append(
        pdf_heading("Специальные функциональные требования по варианту 2", 2)
    )
    story.extend(pdf_bullets(VARIANT_REQUIREMENTS))
    story.append(
        pdf_heading("Перечень материалов, представляемых по итогам практики", 2)
    )
    story.extend(pdf_bullets(DELIVERABLES))
    story.append(Spacer(1, 12))
    story.append(
        pdf_paragraph("Задание выдано «___» ____________ 2026 г.", BODY_NO_INDENT)
    )
    story.append(
        pdf_paragraph(
            f"Руководитель практики: {SUPERVISOR_COLLEGE} / ________________ /",
            BODY_NO_INDENT,
        )
    )
    story.append(
        pdf_paragraph(
            f"Обучающийся: {STUDENT_FULL} / ________________ /",
            BODY_NO_INDENT,
        )
    )
    story.append(
        pdf_paragraph(
            ASSIGNMENT_FOOTER,
            ParagraphStyle(
                "Tmp4",
                parent=BODY_NO_INDENT,
                fontSize=12,
                leading=15,
            ),
        )
    )
    return story


def pdf_diary_title_body() -> list:
    story: list = [pdf_heading("ДНЕВНИК ПРОХОЖДЕНИЯ ПРАКТИКИ", 1)]
    for text, size, bold in diary_title_lines()[6:]:
        if text:
            style = ParagraphStyle(
                f"Diary{size}{bold}",
                parent=BODY_NO_INDENT,
                alignment=TA_CENTER,
                fontSize=size,
                leading=21,
                fontName="TimesNewRoman-Bold" if bold else "TimesNewRoman",
            )
            story.append(pdf_paragraph(text, style))
        else:
            story.append(Spacer(1, 8))
    return story


def pdf_diary_table_body() -> list:
    story: list = [
        Paragraph(
            "Содержание дневника",
            ParagraphStyle(
                "DiaryTableHeading",
                parent=HEAD1_PLAIN,
                fontSize=16,
                leading=21,
            ),
        )
    ]
    story.append(
        pdf_paragraph(
            "Результат деятельности — формирование у студентов первоначальных "
            "практических профессиональных умений в рамках модулей ОПОП СПО "
            "по основным видам профессиональной деятельности.",
            BODY_NO_INDENT,
        )
    )
    story.extend(
        pdf_table(
            "",
            [
                "Дата",
                "Направление деятельности",
                "Содержание деятельности",
                "Достижение результатов (знает, умеет)",
                "Часы",
                "Подпись",
            ],
            [
                [
                    row["date"],
                    row["direction"],
                    row["content"],
                    row["result"],
                    str(row["hours"]),
                    "",
                ]
                for row in DIARY_ROWS
            ],
            [1.6, 3.0, 6.2, 4.0, 1.0, 1.7],
            8.0,
        )
    )
    story.append(
        pdf_paragraph(
            DIARY_NOTE,
            ParagraphStyle(
                "DiaryNote",
                parent=BODY_NO_INDENT,
                fontSize=12,
                leading=15,
            ),
        )
    )
    story.append(Spacer(1, 10))
    story.append(
        pdf_paragraph(
            "Руководитель практики: ______________________________________________",
            BODY_NO_INDENT,
        )
    )
    story.append(
        pdf_paragraph(
            "(подпись, Ф.И.О., должность, название организации)",
            ParagraphStyle(
                "DiarySignature",
                parent=BODY_NO_INDENT,
                alignment=TA_CENTER,
                fontSize=10,
                leading=12,
            ),
        )
    )
    return story


def pdf_diary_body(include_title: bool = True) -> list:
    story: list = []
    if include_title:
        story.extend(pdf_diary_title_body())
        story.append(PageBreak())
    story.extend(pdf_diary_table_body())
    return story


def pdf_toc(page_by_text: dict[str, int]) -> Table:
    data = []
    for level, text in EXPECTED_TOC:
        page = page_by_text.get(text)
        style = TOC_LEVEL2 if level == 2 else TOC_LEVEL1
        data.append(
            [
                Paragraph(escape(text), style),
                Paragraph(str(page) if page is not None else "", TOC_PAGE),
            ]
        )
    table = Table(data, colWidths=[165 * mm, 10 * mm])
    table.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                ("TOPPADDING", (0, 0), (-1, -1), 0),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
            ]
        )
    )
    return table


def pdf_story(page_by_text: dict[str, int]) -> list:
    story: list = [
        Spacer(1, 1),
        NextPageTemplate("Body"),
        PageBreak(),
        *pdf_assignment_body(),
        PageBreak(),
        *pdf_diary_body(),
        PageBreak(),
        Paragraph("СОДЕРЖАНИЕ", HEAD1_PLAIN),
        pdf_toc(page_by_text),
        PageBreak(),
        pdf_heading("ВВЕДЕНИЕ", 1),
        *pdf_blocks(report_content.INTRO),
    ]
    for section in report_content.SECTIONS:
        story.append(PageBreak())
        story.append(pdf_heading(section["title"], 1))
        for subsection in section["subsections"]:
            story.append(pdf_heading(subsection["title"], 2))
            story.extend(pdf_blocks(subsection["blocks"]))
    story.append(PageBreak())
    story.append(pdf_heading("ЗАКЛЮЧЕНИЕ", 1))
    story.extend(pdf_blocks(report_content.CONCLUSION))
    story.append(PageBreak())
    story.append(pdf_heading("СПИСОК ИСТОЧНИКОВ", 1))
    for number, source in enumerate(report_content.SOURCES, start=1):
        story.append(
            pdf_paragraph(f"{number}. {source}", BODY_NO_INDENT)
        )
    story.append(PageBreak())
    story.append(
        pdf_heading("ПРИЛОЖЕНИЕ 1 — ССЫЛКА НА РЕПОЗИТОРИЙ И QR-КОД", 1)
    )
    story.append(
        pdf_paragraph("Ссылка на репозиторий проекта:", BODY_NO_INDENT)
    )
    story.append(
        pdf_paragraph(
            REPO_URL,
            ParagraphStyle(
                "RepoUrl",
                parent=BODY_NO_INDENT,
                alignment=TA_CENTER,
                fontName="CourierNew",
                fontSize=11,
                leading=14,
            ),
        )
    )
    story.extend(
        pdf_figure(
            IMAGES / "repo_qr.png",
            "Рисунок 9 — QR-код для перехода в репозиторий",
            7.0,
        )
    )
    story.extend(
        pdf_table(
            "Таблица 9 — Сведения о репозитории",
            ["Параметр", "Значение"],
            [
                ["Тема проекта", "Система учёта успеваемости студентов"],
                ["Автор", STUDENT_FULL],
                ["Учебная группа", GROUP],
                ["Технологии", "Python 3, Tkinter, SQLite, pytest, Git"],
                ["Ссылка", REPO_URL],
            ],
            [4.0, 13.2],
            9,
        )
    )
    story.append(
        pdf_paragraph(
            "Для перехода к репозиторию достаточно навести камеру телефона "
            "на QR-код или открыть ссылку в браузере. Репозиторий содержит "
            "исходный код, автоматические тесты, README.md и материалы отчёта. "
            "Сведения о репозитории приведены в таблице 9, QR-код — на рисунке 9.",
            BODY_NO_INDENT,
        )
    )
    story.append(PageBreak())
    story.append(
        pdf_heading(
            "ПРИЛОЖЕНИЕ 2 — ДОПОЛНИТЕЛЬНЫЕ СКРИНШОТЫ ИНТЕРФЕЙСА",
            1,
        )
    )
    story.extend(
        pdf_figure(
            SCREENSHOTS / "02_disciplines.png",
            "Рисунок 10 — Вкладка «Дисциплины»",
            16.0,
        )
    )
    story.extend(
        pdf_figure(
            SCREENSHOTS / "07_reports.png",
            "Рисунок 11 — Сводный аналитический отчёт",
            16.0,
        )
    )
    story.append(PageBreak())
    story.append(
        pdf_heading("ПРИЛОЖЕНИЕ 3 — РЕЗУЛЬТАТЫ АВТОМАТИЧЕСКИХ ТЕСТОВ", 1)
    )
    story.append(
        pdf_paragraph(
            "Полный вывод автоматических тестов приведён в листинге 7.",
            BODY_NO_INDENT,
        )
    )
    pytest_text = (DOCS / "pytest_output.txt").read_text(encoding="utf-8")
    story.extend(pdf_code(pytest_text, "Листинг 7 — Полный вывод pytest", 9))
    return story


def build_pdf_report(page_by_text: dict[str, int]) -> tuple[Path, list]:
    document = ReportDocTemplate(str(REPORT_PDF), "report")
    document.build(pdf_story(page_by_text))
    return REPORT_PDF, document.toc_entries


def build_pdf_assignment() -> Path:
    document = BodyDocTemplate(str(ASSIGNMENT_PDF))
    document.build(pdf_assignment_body())
    return ASSIGNMENT_PDF


def build_pdf_diary() -> Path:
    document = ReportDocTemplate(str(DIARY_PDF), "diary")
    story = [
        Spacer(1, 1),
        NextPageTemplate("Body"),
        PageBreak(),
        *pdf_diary_body(include_title=False),
    ]
    document.build(story)
    return DIARY_PDF


def collect_toc() -> dict[str, int]:
    """Двухпроходная сборка: получаем устойчивые номера страниц для оглавления."""
    pages: dict[str, int] = {}
    for _ in range(3):
        _, entries = build_pdf_report(pages)
        new_pages = {text: page for _, text, page in entries}
        if new_pages == pages:
            break
        pages = new_pages
    return pages


def main() -> None:
    pages = collect_toc()
    report_docx = build_docx_report(pages)
    assignment_docx = build_docx_assignment()
    diary_docx = build_docx_diary()
    assignment_pdf = build_pdf_assignment()
    diary_pdf = build_pdf_diary()
    print(f"Создан отчёт DOCX: {report_docx}")
    print(f"Создан отчёт PDF:  {REPORT_PDF}")
    print(f"Создано задание DOCX: {assignment_docx}")
    print(f"Создано задание PDF:  {assignment_pdf}")
    print(f"Создан дневник DOCX: {diary_docx}")
    print(f"Создан дневник PDF:  {diary_pdf}")


if __name__ == "__main__":
    main()
