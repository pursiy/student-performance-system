"""Сервисный слой: бизнес-логика учёта успеваемости."""

from __future__ import annotations

import csv
from datetime import date
from pathlib import Path

from .database import DatabaseManager, DatabaseError, NotFoundError
from .models import Discipline, Grade, Student, ValidationError, grade_label


class UniversityService:
    """Операции над студентами, дисциплинами и оценками.

    Сервис проверяет входные данные и координирует работу DatabaseManager.
    Именно этот класс вызывают интерфейс и автоматические тесты.
    """

    def __init__(self, database: DatabaseManager) -> None:
        self.db = database

    # ------------------------------------------------------------------
    # Студенты
    # ------------------------------------------------------------------
    def register_student(
        self,
        full_name: str,
        group_name: str,
        record_book: str,
        email: str = "",
    ) -> int:
        student = Student(
            full_name=full_name,
            group_name=group_name,
            record_book=record_book,
            email=email,
        )
        return self.db.add_student(student)

    def edit_student(
        self,
        student_id: int,
        full_name: str,
        group_name: str,
        record_book: str,
        email: str = "",
    ) -> None:
        self._require_student(student_id)
        self.db.update_student(
            Student(
                full_name=full_name,
                group_name=group_name,
                record_book=record_book,
                email=email,
                id=student_id,
            )
        )

    def remove_student(self, student_id: int) -> None:
        self._require_student(student_id)
        self.db.delete_student(student_id)

    def students(
        self,
        search: str = "",
        group_name: str = "",
        sort_by: str = "full_name",
        descending: bool = False,
    ) -> list[dict]:
        return self.db.list_students(search, group_name, sort_by, descending)

    def student(self, student_id: int) -> dict:
        return self._require_student(student_id)

    def groups(self) -> list[dict]:
        return self.db.list_groups()

    # ------------------------------------------------------------------
    # Дисциплины
    # ------------------------------------------------------------------
    def add_discipline(self, name: str, teacher: str, credits: int = 1) -> int:
        return self.db.add_discipline(
            Discipline(name=name, teacher=teacher, credits=credits)
        )

    def edit_discipline(
        self, discipline_id: int, name: str, teacher: str, credits: int = 1
    ) -> None:
        self._require_discipline(discipline_id)
        self.db.update_discipline(
            Discipline(
                name=name,
                teacher=teacher,
                credits=credits,
                id=discipline_id,
            )
        )

    def remove_discipline(self, discipline_id: int) -> None:
        self._require_discipline(discipline_id)
        self.db.delete_discipline(discipline_id)

    def disciplines(
        self,
        search: str = "",
        sort_by: str = "name",
        descending: bool = False,
    ) -> list[dict]:
        return self.db.list_disciplines(search, sort_by, descending)

    # ------------------------------------------------------------------
    # Оценки
    # ------------------------------------------------------------------
    def record_grade(
        self,
        student_id: int,
        discipline_id: int,
        value: int,
        grade_date: str | date | None = None,
        comment: str = "",
    ) -> int:
        self._require_student(student_id)
        self._require_discipline(discipline_id)
        if isinstance(grade_date, date):
            grade_date = grade_date.isoformat()
        grade = Grade(
            student_id=student_id,
            discipline_id=discipline_id,
            value=value,
            date=grade_date or date.today().isoformat(),
            comment=comment,
        )
        return self.db.add_grade(grade)

    def edit_grade(
        self,
        grade_id: int,
        student_id: int,
        discipline_id: int,
        value: int,
        grade_date: str | date | None = None,
        comment: str = "",
    ) -> None:
        if self.db.get_grade(grade_id) is None:
            raise NotFoundError("Оценка не найдена.")
        self._require_student(student_id)
        self._require_discipline(discipline_id)
        if isinstance(grade_date, date):
            grade_date = grade_date.isoformat()
        self.db.update_grade(
            Grade(
                student_id=student_id,
                discipline_id=discipline_id,
                value=value,
                date=grade_date or date.today().isoformat(),
                comment=comment,
                id=grade_id,
            )
        )

    def remove_grade(self, grade_id: int) -> None:
        if self.db.get_grade(grade_id) is None:
            raise NotFoundError("Оценка не найдена.")
        self.db.delete_grade(grade_id)

    def grades(
        self,
        student_id: int | None = None,
        discipline_id: int | None = None,
        search: str = "",
        sort_by: str = "date",
        descending: bool = True,
    ) -> list[dict]:
        return self.db.list_grades(
            student_id=student_id,
            discipline_id=discipline_id,
            search=search,
            sort_by=sort_by,
            descending=descending,
        )

    # ------------------------------------------------------------------
    # Аналитика и отчёты
    # ------------------------------------------------------------------
    def student_average(self, student_id: int) -> float | None:
        self._require_student(student_id)
        return self.db.student_average(student_id)

    def ranking(self, limit: int | None = None) -> list[dict]:
        return self.db.ranking(limit)

    def debtors(self) -> list[dict]:
        return self.db.debtors()

    def distribution(self) -> dict[int, int]:
        return self.db.grade_distribution()

    def summary(self) -> dict:
        return self.db.summary()

    def transcript(self, student_id: int) -> dict:
        student = self._require_student(student_id)
        rows = self.db.student_transcript(student_id)
        average = self.db.student_average(student_id)
        quality = 0.0
        if rows:
            total_grades = sum(int(row["grades_count"]) for row in rows)
            excellent = sum(
                int(row["grades_count"])
                for row in rows
                if float(row["average"]) >= 4.5
            )
            quality = round(excellent / total_grades * 100, 1) if total_grades else 0.0
        return {
            "student": student,
            "rows": rows,
            "average": average,
            "quality": quality,
            "disciplines": len(rows),
        }

    def ranking_text(self) -> str:
        rows = self.ranking()
        if not rows:
            return "Рейтинг пока пуст: оценки ещё не выставлены."
        lines = ["РЕЙТИНГ СТУДЕНТОВ", "=" * 72]
        lines.append(f"{'Место':<7}{'Студент':<32}{'Группа':<12}{'Средний балл':>12}")
        lines.append("-" * 72)
        for position, row in enumerate(rows, start=1):
            lines.append(
                f"{position:<7}{row['full_name'][:30]:<32}"
                f"{row['group_name']:<12}{float(row['average']):>12.2f}"
            )
        return "\n".join(lines)

    def debtors_text(self) -> str:
        rows = self.debtors()
        if not rows:
            return "Должников нет: у всех студентов средний балл не ниже 3,0."
        lines = ["СТУДЕНТЫ С АКАДЕМИЧЕСКОЙ ЗАДОЛЖЕННОСТЬЮ", "=" * 72]
        lines.append(f"{'Студент':<32}{'Группа':<12}{'Средний балл':>12}{'Двоек':>8}")
        lines.append("-" * 72)
        for row in rows:
            lines.append(
                f"{row['full_name'][:30]:<32}{row['group_name']:<12}"
                f"{float(row['average']):>12.2f}{int(row['twos']):>8}"
            )
        return "\n".join(lines)

    def disciplines_text(self) -> str:
        rows = self.disciplines(sort_by="average", descending=True)
        if not rows:
            return "Список дисциплин пуст."
        lines = ["СРЕДНИЙ БАЛЛ ПО ДИСЦИПЛИНАМ", "=" * 78]
        lines.append(
            f"{'Дисциплина':<34}{'Преподаватель':<26}{'Средний':>8}{'Оценок':>8}"
        )
        lines.append("-" * 78)
        for row in rows:
            average = (
                f"{float(row['average']):.2f}"
                if row["average"] is not None
                else "—"
            )
            lines.append(
                f"{row['name'][:32]:<34}{row['teacher'][:24]:<26}"
                f"{average:>8}{int(row['grades_count']):>8}"
            )
        return "\n".join(lines)

    def transcript_text(self, student_id: int) -> str:
        report = self.transcript(student_id)
        student = report["student"]
        lines = [
            "ВЕДОМОСТЬ СТУДЕНТА",
            "=" * 78,
            f"Студент: {student['full_name']}",
            f"Группа: {student['group_name']}",
            f"Зачётная книжка: {student['record_book']}",
            "-" * 78,
            f"{'Дисциплина':<34}{'Преподаватель':<24}{'Средний':>8}",
            "-" * 78,
        ]
        for row in report["rows"]:
            lines.append(
                f"{row['discipline_name'][:32]:<34}{row['teacher'][:22]:<24}"
                f"{float(row['average']):>8.2f}"
            )
        average = report["average"]
        lines.extend(
            [
                "-" * 78,
                f"Средний балл: {average:.2f}" if average is not None else "Средний балл: —",
                f"Дисциплин с оценками: {report['disciplines']}",
                f"Доля оценок «отлично»: {report['quality']:.1f}%",
            ]
        )
        distribution = self.distribution()
        if distribution:
            lines.append(
                "Распределение оценок: "
                + ", ".join(
                    f"{grade_label(value)} — {amount}"
                    for value, amount in sorted(distribution.items(), reverse=True)
                )
            )
        return "\n".join(lines)

    def export_grades_csv(self, path: str | Path) -> Path:
        """Сохраняет все оценки в CSV-файл с разделителем «;»."""
        target = Path(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        rows = self.grades(sort_by="student", descending=False)
        with target.open("w", encoding="utf-8-sig", newline="") as stream:
            writer = csv.writer(stream, delimiter=";")
            writer.writerow(
                [
                    "Студент",
                    "Группа",
                    "Дисциплина",
                    "Преподаватель",
                    "Оценка",
                    "Дата",
                    "Комментарий",
                ]
            )
            students = {item["id"]: item for item in self.students()}
            disciplines = {item["id"]: item for item in self.disciplines()}
            for row in rows:
                student = students.get(row["student_id"], {})
                discipline = disciplines.get(row["discipline_id"], {})
                writer.writerow(
                    [
                        row["student_name"],
                        student.get("group_name", ""),
                        row["discipline_name"],
                        discipline.get("teacher", ""),
                        row["value"],
                        row["date"],
                        row["comment"],
                    ]
                )
        return target

    # ------------------------------------------------------------------
    # Вспомогательные методы
    # ------------------------------------------------------------------
    def _require_student(self, student_id: int) -> dict:
        student = self.db.get_student(student_id)
        if student is None:
            raise NotFoundError("Студент не найден.")
        return student

    def _require_discipline(self, discipline_id: int) -> dict:
        discipline = self.db.get_discipline(discipline_id)
        if discipline is None:
            raise NotFoundError("Дисциплина не найдена.")
        return discipline


__all__ = [
    "UniversityService",
    "DatabaseError",
    "NotFoundError",
    "ValidationError",
]
