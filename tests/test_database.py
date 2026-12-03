"""Тесты слоя базы данных."""

from __future__ import annotations

import pytest

from app.database import DatabaseError, DatabaseManager, NotFoundError
from app.models import Discipline, Grade, Student


def add_student(database: DatabaseManager, record_book: str = "1001") -> int:
    return database.add_student(
        Student("Иванов Иван Иванович", "ИСП-21", record_book, "ivanov@test.ru")
    )


def test_schema_contains_related_tables(database: DatabaseManager) -> None:
    tables = {
        row["name"]
        for row in database.connection.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table'"
        )
    }
    assert {"groups", "students", "disciplines", "grades"} <= tables


def test_add_student_creates_group(database: DatabaseManager) -> None:
    student_id = add_student(database)
    student = database.get_student(student_id)
    assert student is not None
    assert student["group_name"] == "ИСП-21"
    assert database.list_groups()[0]["name"] == "ИСП-21"


def test_duplicate_record_book_is_rejected(database: DatabaseManager) -> None:
    add_student(database, "1001")
    with pytest.raises(DatabaseError):
        add_student(database, "1001")


def test_student_update_and_delete(database: DatabaseManager) -> None:
    student_id = add_student(database)
    database.update_student(
        Student(
            "Петров Пётр Петрович",
            "ИСП-22",
            "2002",
            "petrov@test.ru",
            id=student_id,
        )
    )
    updated = database.get_student(student_id)
    assert updated["full_name"] == "Петров Пётр Петрович"
    assert updated["group_name"] == "ИСП-22"
    database.delete_student(student_id)
    assert database.get_student(student_id) is None
    with pytest.raises(NotFoundError):
        database.delete_student(student_id)


def test_discipline_crud(database: DatabaseManager) -> None:
    discipline_id = database.add_discipline(
        Discipline("Базы данных", "Морозова А.В.", 3)
    )
    database.update_discipline(
        Discipline("Базы данных и SQL", "Морозова А.В.", 4, id=discipline_id)
    )
    discipline = database.get_discipline(discipline_id)
    assert discipline["name"] == "Базы данных и SQL"
    assert discipline["credits"] == 4
    database.delete_discipline(discipline_id)
    assert database.get_discipline(discipline_id) is None


def test_grade_crud_and_cascade(database: DatabaseManager) -> None:
    student_id = add_student(database)
    discipline_id = database.add_discipline(
        Discipline("Python", "Ткачев П.С.", 4)
    )
    grade_id = database.add_grade(Grade(student_id, discipline_id, 5, "2026-09-15"))
    database.update_grade(
        Grade(student_id, discipline_id, 4, "2026-09-20", "Исправлено", grade_id)
    )
    assert database.get_grade(grade_id)["value"] == 4
    database.delete_student(student_id)
    assert database.list_grades(student_id=student_id) == []


def test_search_filter_and_sort(database: DatabaseManager) -> None:
    add_student(database, "1001")
    database.add_student(Student("Петрова Анна", "ИСП-22", "1002"))
    assert len(database.list_students(search="Петрова")) == 1
    assert len(database.list_students(group_name="ИСП-21")) == 1
    rows = database.list_students(sort_by="group_name", descending=True)
    assert rows[0]["group_name"] == "ИСП-22"


def test_analytics(database: DatabaseManager) -> None:
    student_id = add_student(database)
    discipline_id = database.add_discipline(Discipline("Python", "Ткачев П.С.", 4))
    database.add_grade(Grade(student_id, discipline_id, 5, "2026-09-01"))
    database.add_grade(Grade(student_id, discipline_id, 4, "2026-09-02"))
    assert database.student_average(student_id) == 4.5
    assert database.discipline_average(discipline_id) == 4.5
    assert database.ranking()[0]["grades_count"] == 2
    assert database.grade_distribution() == {4: 1, 5: 1}
    assert database.summary()["students"] == 1
