"""Заполнение базы демонстрационными данными.

Запуск:
    python seed.py
    python seed.py --keep   # не удалять существующую базу
"""

from __future__ import annotations

import argparse
import random
from datetime import date, timedelta
from pathlib import Path

from app.database import DatabaseManager
from app.services import UniversityService

DB_PATH = Path(__file__).resolve().parent / "data" / "university.db"

GROUPS = [
    ("ИСП-21", 2, "Информационные системы и программирование"),
    ("ИСП-22", 2, "Информационные системы и программирование"),
    ("ИСП-23", 3, "Информационные системы и программирование"),
]

STUDENTS = [
    ("Алексеева Мария Сергеевна", "ИСП-21", "2026001", "alekseeva@example.ru"),
    ("Белов Артём Игоревич", "ИСП-21", "2026002", "belov@example.ru"),
    ("Волкова Дарья Павловна", "ИСП-21", "2026003", "volkova@example.ru"),
    ("Громов Никита Алексеевич", "ИСП-21", "2026004", "gromov@example.ru"),
    ("Дмитриева Полина Олеговна", "ИСП-21", "2026005", "dmitrieva@example.ru"),
    ("Егоров Максим Витальевич", "ИСП-22", "2026006", "egorov@example.ru"),
    ("Жукова Анна Андреевна", "ИСП-22", "2026007", "zhukova@example.ru"),
    ("Зайцев Кирилл Романович", "ИСП-22", "2026008", "zaytsev@example.ru"),
    ("Иванова Елизавета Денисовна", "ИСП-22", "2026009", "ivanova@example.ru"),
    ("Козлов Даниил Сергеевич", "ИСП-22", "2026010", "kozlov@example.ru"),
    ("Лебедева Софья Максимовна", "ИСП-23", "2026011", "lebedeva@example.ru"),
    ("Морозов Владислав Ильич", "ИСП-23", "2026012", "morozov@example.ru"),
    ("Никитина Алиса Евгеньевна", "ИСП-23", "2026013", "nikitina@example.ru"),
    ("Орлов Тимур Александрович", "ИСП-23", "2026014", "orlov@example.ru"),
    ("Павлова Ксения Игоревна", "ИСП-23", "2026015", "pavlova@example.ru"),
]

DISCIPLINES = [
    ("Основы программирования на Python", "Ткачев Павел Сергеевич", 4),
    ("Базы данных и SQL", "Морозова Анна Викторовна", 3),
    ("Веб-технологии", "Соколов Дмитрий Ильич", 3),
    ("Объектно-ориентированное программирование", "Кузнецова Елена Анатольевна", 4),
    ("Информационные системы", "Лебедев Михаил Николаевич", 3),
    ("Математические основы информатики", "Орлова Наталья Владимировна", 4),
    ("Компьютерные сети", "Федоров Алексей Андреевич", 3),
    ("Проектирование пользовательских интерфейсов", "Белова Ирина Сергеевна", 3),
]

COMMENTS = [
    "Лабораторная работа защищена.",
    "Контрольная работа.",
    "Практическое задание выполнено полностью.",
    "Требуется доработка решения.",
    "Ответ на семинаре.",
    "Итоговая работа по разделу.",
    "Задание выполнено с незначительными замечаниями.",
    "Активная работа на занятии.",
]


def seed_database(path: Path = DB_PATH, keep_existing: bool = False) -> None:
    """Создаёт базу и заполняет её демонстрационными данными."""
    if path.exists() and not keep_existing:
        path.unlink()
    database = DatabaseManager(path)
    service = UniversityService(database)
    rng = random.Random(42)

    for group_name, course, faculty in GROUPS:
        database.get_or_create_group(group_name, course, faculty)

    for full_name, group_name, record_book, email in STUDENTS:
        service.register_student(full_name, group_name, record_book, email)

    for name, teacher, credits in DISCIPLINES:
        service.add_discipline(name, teacher, credits)

    students = service.students()
    disciplines = service.disciplines()
    start = date(2026, 9, 7)

    for student_index, student in enumerate(students):
        # У каждого студента 6–8 дисциплин; у части студентов есть двойки.
        count = 6 + student_index % 3
        selected = disciplines[:count]
        for discipline in selected:
            value = rng.choices(
                [5, 4, 3, 2],
                weights=[34, 38, 20, 8],
                k=1,
            )[0]
            if student_index in {4, 9, 12} and discipline["name"] in {
                "Базы данных и SQL",
                "Математические основы информатики",
            }:
                value = 2
            grade_date = start + timedelta(days=rng.randint(0, 90))
            service.record_grade(
                student["id"],
                discipline["id"],
                value,
                grade_date,
                rng.choice(COMMENTS) if rng.random() < 0.45 else "",
            )

    print(f"База данных создана: {path}")
    print(
        "Студентов: {students}, дисциплин: {disciplines}, оценок: {grades}".format(
            **service.summary()
        )
    )
    database.close()


def main() -> None:
    parser = argparse.ArgumentParser(description="Демонстрационные данные")
    parser.add_argument("--keep", action="store_true", help="Не удалять базу")
    args = parser.parse_args()
    seed_database(keep_existing=args.keep)


if __name__ == "__main__":
    main()
