"""Общие фикстуры для автоматических тестов."""

from __future__ import annotations

import os

import pytest

from app.config import MySQLConfig
from app.database import DatabaseManager
from app.services import UniversityService


@pytest.fixture()
def database() -> DatabaseManager:
    test_database = os.environ.get(
        "MYSQL_TEST_DATABASE", "student_performance_test"
    )
    config = MySQLConfig.from_env().with_database(test_database)
    db = DatabaseManager(config=config)
    db.reset()
    yield db
    db.close()


@pytest.fixture()
def service(database: DatabaseManager) -> UniversityService:
    return UniversityService(database)


@pytest.fixture()
def filled_service(service: UniversityService) -> UniversityService:
    """Небольшой набор связанных данных для сценарных тестов."""
    service.register_student("Бокарев Валерий Вячеславович", "ИСП-21", "1001", "bokarev@test.ru")
    service.register_student("Петрова Анна Сергеевна", "ИСП-21", "1002", "petrova@test.ru")
    service.register_student("Сидоров Олег Павлович", "ИСП-22", "1003", "sidorov@test.ru")
    service.add_discipline("Программирование на Python", "Ткачев П.С.", 4)
    service.add_discipline("Базы данных", "Морозова А.В.", 3)
    service.record_grade(1, 1, 5, "2026-09-15", "Отлично")
    service.record_grade(1, 2, 4, "2026-10-01", "")
    service.record_grade(2, 1, 4, "2026-09-16", "")
    service.record_grade(2, 2, 3, "2026-10-02", "")
    service.record_grade(3, 1, 2, "2026-09-17", "Требуется пересдача")
    return service
