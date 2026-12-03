"""Общие фикстуры для автоматических тестов."""

from __future__ import annotations

import pytest

from app.database import DatabaseManager
from app.services import UniversityService


@pytest.fixture()
def database() -> DatabaseManager:
    db = DatabaseManager(":memory:")
    yield db
    db.close()


@pytest.fixture()
def service(database: DatabaseManager) -> UniversityService:
    return UniversityService(database)


@pytest.fixture()
def filled_service(service: UniversityService) -> UniversityService:
    """Небольшой набор связанных данных для сценарных тестов."""
    service.register_student("Иванов Иван Иванович", "ИСП-21", "1001", "ivanov@test.ru")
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
