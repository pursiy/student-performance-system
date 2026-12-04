"""Генерация схем и QR-кода для отчёта."""

from __future__ import annotations

import os
from pathlib import Path

import qrcode
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
IMAGES = ROOT / "images"
FONT_REGULAR = Path(r"C:\Windows\Fonts\arial.ttf")
FONT_BOLD = Path(r"C:\Windows\Fonts\arialbd.ttf")
REPO_URL = os.environ.get(
    "REPO_URL", "https://github.com/username/student-performance-system"
)


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    path = FONT_BOLD if bold else FONT_REGULAR
    return ImageFont.truetype(str(path), size)


def center_text(
    draw: ImageDraw.ImageDraw,
    box: tuple[int, int, int, int],
    text: str,
    text_font: ImageFont.FreeTypeFont,
    fill: str = "#1f2d3d",
    spacing: int = 6,
) -> None:
    """Рисует многострочный текст по центру прямоугольника."""
    left, top, right, bottom = box
    lines = text.split("\n")
    heights = []
    widths = []
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=text_font)
        widths.append(bbox[2] - bbox[0])
        heights.append(bbox[3] - bbox[1])
    total_height = sum(heights) + spacing * (len(lines) - 1)
    y = top + (bottom - top - total_height) / 2
    for line, width, height in zip(lines, widths, heights):
        x = left + (right - left - width) / 2
        draw.text((x, y), line, font=text_font, fill=fill)
        y += height + spacing


def rounded_box(
    draw: ImageDraw.ImageDraw,
    box: tuple[int, int, int, int],
    fill: str,
    outline: str,
    radius: int = 18,
    width: int = 2,
) -> None:
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def arrow(
    draw: ImageDraw.ImageDraw,
    start: tuple[int, int],
    end: tuple[int, int],
    color: str = "#4c6b8a",
    width: int = 3,
) -> None:
    draw.line([start, end], fill=color, width=width)
    x1, y1 = start
    x2, y2 = end
    if abs(x2 - x1) >= abs(y2 - y1):
        direction = 1 if x2 > x1 else -1
        points = [(x2, y2), (x2 - 12 * direction, y2 - 7), (x2 - 12 * direction, y2 + 7)]
    else:
        direction = 1 if y2 > y1 else -1
        points = [(x2, y2), (x2 - 7, y2 - 12 * direction), (x2 + 7, y2 - 12 * direction)]
    draw.polygon(points, fill=color)


def build_architecture() -> Path:
    image = Image.new("RGB", (1500, 980), "#ffffff")
    draw = ImageDraw.Draw(image)
    draw.text((60, 35), "Архитектура приложения", font=font(36, True), fill="#1f3a5f")
    draw.text(
        (60, 85),
        "Разделение ответственности между модулями Python-приложения",
        font=font(19),
        fill="#5b7086",
    )

    layers = [
        (
            (120, 150, 1380, 270),
            "#eaf2fb",
            "#2d5488",
            "Пользователь",
            "Методист  •  преподаватель  •  студент",
            "Работа с приложением через графическое окно",
        ),
        (
            (120, 310, 1380, 470),
            "#dceaf9",
            "#2d5488",
            "Представление — app/ui.py",
            "Tkinter: вкладки «Студенты», «Дисциплины», «Оценки», «Отчёты»",
            "Диалоги добавления и редактирования, таблицы, поиск, обработка ошибок",
        ),
        (
            (120, 510, 1380, 670),
            "#fff3df",
            "#b7791f",
            "Бизнес-логика — app/services.py",
            "UniversityService: сценарии учёта, расчёт среднего балла, рейтинг, должники",
            "Проверка данных, формирование ведомости и экспорт CSV",
        ),
        (
            (120, 710, 1380, 840),
            "#e8f4ec",
            "#24704a",
            "Доступ к данным — app/database.py",
            "DatabaseManager: CRUD, параметризованные SQL-запросы, транзакции",
            "Схема БД, индексы, внешние ключи, аналитические запросы",
        ),
        (
            (420, 880, 1080, 960),
            "#f1f3f6",
            "#5b7086",
            "MySQL — база данных student_performance",
            "InnoDB  •  utf8mb4  •  groups, students, disciplines, grades",
            "",
        ),
    ]

    for box, fill, outline, title, subtitle, description in layers:
        rounded_box(draw, box, fill, outline)
        left, top, right, bottom = box
        draw.text((left + 28, top + 18), title, font=font(25, True), fill=outline)
        draw.text((left + 28, top + 58), subtitle, font=font(17), fill="#26384b")
        if description:
            draw.text((left + 28, top + 88), description, font=font(15), fill="#5b7086")

    for y1, y2 in [(270, 310), (470, 510), (670, 710), (840, 880)]:
        arrow(draw, (750, y1), (750, y2))

    draw.text(
        (60, 930),
        "Направление вызовов: сверху вниз. Слой представления не содержит SQL-запросов.",
        font=font(16),
        fill="#5b7086",
    )
    target = IMAGES / "architecture.png"
    image.save(target)
    return target


def draw_table(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    width: int,
    title: str,
    fields: list[tuple[str, str]],
    header_color: str = "#2d5488",
) -> tuple[int, int, int, int]:
    row_height = 39
    header_height = 58
    height = header_height + row_height * len(fields)
    draw.rounded_rectangle(
        (x + 8, y + 9, x + width + 8, y + height + 9),
        radius=16,
        fill="#e8edf3",
    )
    draw.rounded_rectangle(
        (x, y, x + width, y + height),
        radius=16,
        fill="#ffffff",
        outline="#8aa4bf",
        width=2,
    )
    draw.rounded_rectangle(
        (x, y, x + width, y + header_height),
        radius=16,
        fill=header_color,
    )
    draw.rectangle((x, y + header_height - 16, x + width, y + header_height), fill=header_color)
    center_text(
        draw,
        (x, y + 6, x + width, y + header_height - 6),
        title,
        font(22, True),
        "#ffffff",
    )
    for index, (name, description) in enumerate(fields):
        top = y + header_height + index * row_height
        if index % 2 == 1:
            draw.rectangle((x + 2, top, x + width - 2, top + row_height), fill="#f5f8fb")
        draw.text((x + 18, top + 9), name, font=font(16, True), fill="#1f2d3d")
        draw.text((x + 205, top + 10), description, font=font(15), fill="#5b7086")
    return x, y, x + width, y + height


def build_er() -> Path:
    image = Image.new("RGB", (1600, 1000), "#ffffff")
    draw = ImageDraw.Draw(image)
    draw.text((55, 30), "ER-диаграмма базы данных", font=font(36, True), fill="#1f3a5f")
    draw.text(
        (55, 80),
        "Четыре логически связанные таблицы MySQL (InnoDB)",
        font=font(19),
        fill="#5b7086",
    )

    groups = draw_table(
        draw,
        60,
        160,
        380,
        "groups — учебные группы",
        [
            ("id  PK", "целое, автоинкремент"),
            ("name", "название группы, уникальное"),
            ("course", "курс (1–4)"),
            ("faculty", "факультет / направление"),
        ],
    )
    students = draw_table(
        draw,
        610,
        160,
        430,
        "students — студенты",
        [
            ("id  PK", "целое, автоинкремент"),
            ("full_name", "ФИО студента"),
            ("group_id  FK", "ссылка на groups.id"),
            ("record_book", "номер зачётной книжки, уникальный"),
            ("email", "электронная почта"),
            ("created_at", "дата добавления"),
        ],
    )
    grades = draw_table(
        draw,
        610,
        540,
        430,
        "grades — оценки",
        [
            ("id  PK", "целое, автоинкремент"),
            ("student_id  FK", "ссылка на students.id"),
            ("discipline_id  FK", "ссылка на disciplines.id"),
            ("value", "оценка 2–5"),
            ("date", "дата выставления"),
            ("comment", "комментарий преподавателя"),
        ],
        header_color="#b7791f",
    )
    disciplines = draw_table(
        draw,
        1120,
        540,
        420,
        "disciplines — дисциплины",
        [
            ("id  PK", "целое, автоинкремент"),
            ("name", "название, уникальное"),
            ("teacher", "ФИО преподавателя"),
            ("credits", "зачётные единицы (1–10)"),
        ],
        header_color="#24704a",
    )

    # groups 1 ---- * students
    start = (groups[2], 300)
    end = (students[0], 300)
    draw.line([start, end], fill="#4c6b8a", width=3)
    draw.text(((start[0] + end[0]) // 2 - 16, 270), "1 : N", font=font(17, True), fill="#4c6b8a")
    draw.ellipse((start[0] - 9, start[1] - 9, start[0] + 9, start[1] + 9), fill="#4c6b8a")
    draw.line([(end[0] - 18, end[1] - 14), (end[0], end[1]), (end[0] - 18, end[1] + 14)], fill="#4c6b8a", width=3)

    # students 1 ---- * grades
    start = (825, students[3])
    end = (825, grades[1])
    draw.line([start, end], fill="#4c6b8a", width=3)
    draw.text((840, (start[1] + end[1]) // 2), "1 : N", font=font(17, True), fill="#4c6b8a")
    draw.ellipse((start[0] - 9, start[1] - 9, start[0] + 9, start[1] + 9), fill="#4c6b8a")
    draw.line([(end[0] - 18, end[1] - 14), (end[0], end[1]), (end[0] - 18, end[1] + 14)], fill="#4c6b8a", width=3)

    # disciplines 1 ---- * grades
    start = (disciplines[0], 720)
    end = (grades[2], 720)
    draw.line([start, end], fill="#4c6b8a", width=3)
    draw.text(((start[0] + end[0]) // 2 - 16, 690), "1 : N", font=font(17, True), fill="#4c6b8a")
    draw.ellipse((start[0] - 9, start[1] - 9, start[0] + 9, start[1] + 9), fill="#4c6b8a")
    draw.line([(end[0] + 18, end[1] - 14), (end[0], end[1]), (end[0] + 18, end[1] + 14)], fill="#4c6b8a", width=3)

    draw.text(
        (55, 940),
        "PK — первичный ключ; FK — внешний ключ. Удаление студента или дисциплины каскадно удаляет связанные оценки.",
        font=font(15),
        fill="#5b7086",
    )
    target = IMAGES / "er_diagram.png"
    image.save(target)
    return target


def build_qr() -> Path:
    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=10,
        border=3,
    )
    qr.add_data(REPO_URL)
    qr.make(fit=True)
    image = qr.make_image(fill_color="#1f3a5f", back_color="white").convert("RGB")
    image = image.resize((520, 520), Image.Resampling.NEAREST)
    target = IMAGES / "repo_qr.png"
    image.save(target)
    return target


def build_distribution() -> Path:
    """Небольшая диаграмма распределения оценок по демонстрационным данным."""
    values = {5: 31, 4: 36, 3: 25, 2: 13}
    image = Image.new("RGB", (1200, 520), "#ffffff")
    draw = ImageDraw.Draw(image)
    draw.text((50, 30), "Распределение оценок в демонстрационной базе", font=font(30, True), fill="#1f3a5f")
    draw.text((50, 76), "Всего 105 оценок по 15 студентам", font=font(17), fill="#5b7086")
    chart_left, chart_top, chart_bottom = 110, 130, 440
    max_value = max(values.values())
    bar_width = 150
    gap = 80
    colors = {5: "#24704a", 4: "#4f9d72", 3: "#e8a33d", 2: "#b03a2e"}
    for index, (value, amount) in enumerate(values.items()):
        x = chart_left + index * (bar_width + gap)
        bar_height = int((amount / max_value) * (chart_bottom - chart_top))
        y = chart_bottom - bar_height
        draw.rounded_rectangle(
            (x, y, x + bar_width, chart_bottom),
            radius=10,
            fill=colors[value],
        )
        center_text(
            draw,
            (x, y - 38, x + bar_width, y - 4),
            str(amount),
            font(22, True),
            colors[value],
        )
        center_text(
            draw,
            (x, chart_bottom + 10, x + bar_width, chart_bottom + 48),
            f"Оценка {value}",
            font(18),
            "#26384b",
        )
    target = IMAGES / "distribution.png"
    image.save(target)
    return target


def main() -> None:
    IMAGES.mkdir(parents=True, exist_ok=True)
    for builder in (build_architecture, build_er, build_qr, build_distribution):
        print(builder())


if __name__ == "__main__":
    main()
