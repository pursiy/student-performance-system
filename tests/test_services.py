"""Сценарные тесты сервисного слоя."""

from __future__ import annotations

import csv

import pytest

from app.database import NotFoundError
from app.models import ValidationError
from app.services import UniversityService


def test_register_and_edit_student(service: UniversityService) -> None:
    student_id = service.register_student(
        "Бокарев Валерий Вячеславович", "ИСП-21", "1001", "bokarev@test.ru"
    )
    service.edit_student(student_id, "Бокарев В.В.", "ИСП-22", "1001", "")
    student = service.student(student_id)
    assert student["full_name"] == "Бокарев В.В."
    assert student["group_name"] == "ИСП-22"


def test_register_student_validation(service: UniversityService) -> None:
    with pytest.raises(ValidationError):
        service.register_student("", "ИСП-21", "1001")


def test_record_grade_and_average(service: UniversityService) -> None:
    student_id = service.register_student("Бокарев Валерий", "ИСП-21", "1001")
    discipline_id = service.add_discipline("Python", "Ткачев П.С.", 4)
    service.record_grade(student_id, discipline_id, 5, "2026-09-01")
    service.record_grade(student_id, discipline_id, 4, "2026-09-02")
    assert service.student_average(student_id) == 4.5
    assert len(service.grades(student_id=student_id)) == 2


def test_grade_requires_existing_student(service: UniversityService) -> None:
    discipline_id = service.add_discipline("Python", "Ткачев П.С.", 4)
    with pytest.raises(NotFoundError):
        service.record_grade(999, discipline_id, 5)


def test_edit_and_remove_grade(service: UniversityService) -> None:
    student_id = service.register_student("Бокарев Валерий", "ИСП-21", "1001")
    discipline_id = service.add_discipline("Python", "Ткачев П.С.", 4)
    grade_id = service.record_grade(student_id, discipline_id, 3, "2026-09-01")
    service.edit_grade(grade_id, student_id, discipline_id, 5, "2026-09-02", "")
    assert service.student_average(student_id) == 5.0
    service.remove_grade(grade_id)
    assert service.student_average(student_id) is None


def test_transcript_report(filled_service: UniversityService) -> None:
    report = filled_service.transcript(1)
    assert report["student"]["full_name"] == "Бокарев Валерий Вячеславович"
    assert len(report["rows"]) == 2
    assert report["average"] == 4.5
    assert "ВЕДОМОСТЬ СТУДЕНТА" in filled_service.transcript_text(1)


def test_ranking_and_debtors(filled_service: UniversityService) -> None:
    ranking = filled_service.ranking()
    assert ranking[0]["full_name"] == "Бокарев Валерий Вячеславович"
    debtors = filled_service.debtors()
    assert any(row["full_name"] == "Сидоров Олег Павлович" for row in debtors)
    assert "РЕЙТИНГ СТУДЕНТОВ" in filled_service.ranking_text()
    assert "ЗАДОЛЖЕННОСТЬЮ" in filled_service.debtors_text()


def test_discipline_report(filled_service: UniversityService) -> None:
    text = filled_service.disciplines_text()
    assert "СРЕДНИЙ БАЛЛ ПО ДИСЦИПЛИНАМ" in text
    assert "Python" in text


def test_export_grades_csv(filled_service: UniversityService, tmp_path) -> None:
    target = filled_service.export_grades_csv(tmp_path / "grades.csv")
    with target.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.reader(stream, delimiter=";"))
    assert rows[0][0] == "Студент"
    assert len(rows) == 6


def test_student_search_and_filter(filled_service: UniversityService) -> None:
    assert len(filled_service.students(search="Петрова")) == 1
    assert len(filled_service.students(group_name="ИСП-21")) == 2
    assert len(filled_service.disciplines(search="Базы")) == 1


def test_summary_and_distribution(filled_service: UniversityService) -> None:
    summary = filled_service.summary()
    assert summary["students"] == 3
    assert summary["disciplines"] == 2
    assert summary["grades"] == 5
    assert filled_service.distribution() == {2: 1, 3: 1, 4: 2, 5: 1}
