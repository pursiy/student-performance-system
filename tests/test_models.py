"""Тесты моделей и валидации."""

from __future__ import annotations

import pytest

from app.models import (
    Discipline,
    Grade,
    Student,
    ValidationError,
    average_grade,
    grade_label,
)


def test_student_normalizes_spaces() -> None:
    student = Student("  Бокарев   Валерий  ", " ИСП-21 ", " 1001 ")
    student.validate()
    assert student.full_name == "Бокарев Валерий"
    assert student.group_name == "ИСП-21"


@pytest.mark.parametrize("field", ["full_name", "group_name", "record_book"])
def test_student_rejects_empty_required_field(field: str) -> None:
    values = {
        "full_name": "Бокарев Валерий",
        "group_name": "ИСП-21",
        "record_book": "1001",
    }
    values[field] = "   "
    with pytest.raises(ValidationError):
        Student(**values).validate()


def test_student_rejects_invalid_email() -> None:
    student = Student("Бокарев Валерий", "ИСП-21", "1001", "invalid-email")
    with pytest.raises(ValidationError):
        student.validate()


def test_discipline_credits_range() -> None:
    with pytest.raises(ValidationError):
        Discipline("Python", "Ткачев П.С.", 0).validate()
    with pytest.raises(ValidationError):
        Discipline("Python", "Ткачев П.С.", 11).validate()


def test_grade_validation_and_default_date() -> None:
    grade = Grade(1, 1, 5)
    grade.validate()
    assert grade.date


@pytest.mark.parametrize("value", [1, 6, 4.5, "5"])
def test_grade_rejects_invalid_value(value) -> None:
    with pytest.raises(ValidationError):
        Grade(1, 1, value).validate()  # type: ignore[arg-type]


def test_grade_rejects_invalid_date() -> None:
    with pytest.raises(ValidationError):
        Grade(1, 1, 5, "15.09.2026").validate()


def test_average_grade_and_label() -> None:
    grades = [Grade(1, 1, 5), Grade(1, 2, 4), Grade(1, 3, 3)]
    assert average_grade(grades) == 4.0
    assert average_grade([]) is None
    assert grade_label(5) == "отлично"
    assert grade_label(2) == "неудовлетворительно"
