"""Генерация скриншотов приложения для отчёта.

Запуск из корня проекта:
    python docs/generate_screenshots.py
"""

from __future__ import annotations

import sys
import time
from pathlib import Path

from PIL import ImageGrab

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.database import DatabaseManager
from app.services import UniversityService
from app.ui import Application

SCREENSHOTS = Path(__file__).resolve().parent / "screenshots"
DB_PATH = ROOT / "data" / "university.db"


def capture(app: Application, name: str) -> None:
    app.update_idletasks()
    app.update()
    time.sleep(0.5)
    x = app.winfo_rootx()
    y = app.winfo_rooty()
    width = app.winfo_width()
    height = app.winfo_height()
    image = ImageGrab.grab(bbox=(x, y, x + width, y + height))
    target = SCREENSHOTS / name
    image.save(target)
    print(f"Сохранён скриншот: {target}")


def main() -> None:
    SCREENSHOTS.mkdir(parents=True, exist_ok=True)
    database = DatabaseManager(DB_PATH)
    service = UniversityService(database)
    app = Application(service)
    app.geometry("1280x800+40+30")
    app.update()
    time.sleep(1)

    app.notebook.select(0)
    capture(app, "01_students.png")

    app.notebook.select(1)
    capture(app, "02_disciplines.png")

    app.notebook.select(2)
    first_student = next(iter(app._student_choices))
    app.grade_student_filter.set(first_student)
    app.refresh_grades()
    capture(app, "03_grades.png")

    app.notebook.select(3)
    app.show_overview()
    capture(app, "07_reports.png")

    app.report_student.set(first_student)
    app.show_transcript()
    capture(app, "04_transcript.png")

    app.show_ranking()
    capture(app, "05_ranking.png")

    app.show_debtors()
    capture(app, "06_debtors.png")

    app.destroy()
    database.close()


if __name__ == "__main__":
    main()
