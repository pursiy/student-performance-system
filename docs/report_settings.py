"""Общие данные для документов по учебной практике."""

from __future__ import annotations

import os

STUDENT_FULL = "Иванов Иван Иванович"
STUDENT_GENITIVE = "Иванова Ивана Ивановича"
STUDENT_SHORT = "Иванов И."
GROUP = "ИСП-21"
COURSE = "2"
SPECIALTY = "09.02.07 Информационные системы и программирование"
ORGANIZATION = "ЧУПО «Высшая школа предпринимательства»"
ORGANIZATION_SHORT = "ЧУПО «ВШП»"
PRACTICE_TYPE = "учебная"
PRACTICE_CODE = "УП.01"
PRACTICE_NAME = (
    "УП.01 — Учебная практика профессионального модуля ПМ.01 "
    "«Разработка модулей программного обеспечения»"
)
DATE_START = "30.11.2026"
DATE_END = "20.12.2026"
CITY = "Тверь"
YEAR = "2026"
REPO_URL = os.environ.get(
    "REPO_URL", "https://github.com/username/student-performance-system"
)

SUPERVISOR_ORGANIZATION = "____________________________"
SUPERVISOR_COLLEGE = "____________________________"
