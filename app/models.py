"""Модели предметной области и правила валидации.

Модуль содержит классы Student, Discipline и Grade. Валидация вынесена
в методы моделей, чтобы одинаковые правила использовались и интерфейсом,
и сервисным слоем, и тестами.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Iterable


class ValidationError(ValueError):
    """Ошибка проверки введённых пользователем данных."""


def _required_text(value: str, field_name: str, max_length: int = 200) -> str:
    """Проверяет обязательное текстовое поле и возвращает его без пробелов."""
    if not isinstance(value, str) or not value.strip():
        raise ValidationError(f"Поле «{field_name}» не может быть пустым.")
    value = " ".join(value.split())
    if len(value) > max_length:
        raise ValidationError(
            f"Поле «{field_name}» не должно превышать {max_length} символов."
        )
    return value


@dataclass(slots=True)
class Student:
    """Студент учебной группы."""

    full_name: str
    group_name: str
    record_book: str
    email: str = ""
    id: int | None = None

    def validate(self) -> None:
        self.full_name = _required_text(self.full_name, "ФИО студента", 120)
        self.group_name = _required_text(self.group_name, "Учебная группа", 30)
        self.record_book = _required_text(self.record_book, "Номер зачётной книжки", 20)
        self.email = self.email.strip()
        if self.email:
            if "@" not in self.email or "." not in self.email.rsplit("@", 1)[-1]:
                raise ValidationError("Укажите корректный адрес электронной почты.")
            if len(self.email) > 120:
                raise ValidationError("Адрес электронной почты слишком длинный.")


@dataclass(slots=True)
class Discipline:
    """Учебная дисциплина."""

    name: str
    teacher: str
    credits: int = 1
    id: int | None = None

    def validate(self) -> None:
        self.name = _required_text(self.name, "Название дисциплины", 120)
        self.teacher = _required_text(self.teacher, "Преподаватель", 120)
        if not isinstance(self.credits, int) or not 1 <= self.credits <= 10:
            raise ValidationError("Количество зачётных единиц должно быть от 1 до 10.")


@dataclass(slots=True)
class Grade:
    """Оценка студента по дисциплине."""

    student_id: int
    discipline_id: int
    value: int
    date: str = ""
    comment: str = ""
    id: int | None = None

    def validate(self) -> None:
        if not isinstance(self.student_id, int) or self.student_id <= 0:
            raise ValidationError("Не выбран студент.")
        if not isinstance(self.discipline_id, int) or self.discipline_id <= 0:
            raise ValidationError("Не выбрана дисциплина.")
        if not isinstance(self.value, int) or not 2 <= self.value <= 5:
            raise ValidationError("Оценка должна быть целым числом от 2 до 5.")

        if not self.date:
            self.date = date.today().isoformat()
        try:
            date.fromisoformat(self.date)
        except ValueError as error:
            raise ValidationError(
                "Дата должна быть указана в формате ГГГГ-ММ-ДД."
            ) from error

        self.comment = self.comment.strip()
        if len(self.comment) > 250:
            raise ValidationError("Комментарий не должен превышать 250 символов.")


def average_grade(grades: Iterable[Grade]) -> float | None:
    """Возвращает средний балл по переданным оценкам или None."""
    values = [grade.value for grade in grades]
    if not values:
        return None
    return round(sum(values) / len(values), 2)


def grade_label(value: int) -> str:
    """Текстовая расшифровка оценки."""
    return {
        5: "отлично",
        4: "хорошо",
        3: "удовлетворительно",
        2: "неудовлетворительно",
    }.get(value, "нет оценки")
