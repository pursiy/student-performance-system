"""Слой работы с базой данных SQLite.

Класс DatabaseManager инкапсулирует подключение, схему и все SQL-запросы.
Остальные части приложения не работают с sqlite3 напрямую.
"""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

from .models import Discipline, Grade, Student

SCHEMA = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS groups (
    id      INTEGER PRIMARY KEY AUTOINCREMENT,
    name    TEXT NOT NULL UNIQUE,
    course  INTEGER NOT NULL DEFAULT 1 CHECK (course BETWEEN 1 AND 4),
    faculty TEXT NOT NULL DEFAULT ''
);

CREATE TABLE IF NOT EXISTS students (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name   TEXT NOT NULL,
    group_id    INTEGER NOT NULL,
    record_book TEXT NOT NULL UNIQUE,
    email       TEXT NOT NULL DEFAULT '',
    created_at  TEXT NOT NULL DEFAULT (date('now')),
    FOREIGN KEY (group_id) REFERENCES groups (id) ON DELETE RESTRICT
);

CREATE TABLE IF NOT EXISTS disciplines (
    id      INTEGER PRIMARY KEY AUTOINCREMENT,
    name    TEXT NOT NULL UNIQUE,
    teacher TEXT NOT NULL,
    credits INTEGER NOT NULL DEFAULT 1 CHECK (credits BETWEEN 1 AND 10)
);

CREATE TABLE IF NOT EXISTS grades (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id    INTEGER NOT NULL,
    discipline_id INTEGER NOT NULL,
    value         INTEGER NOT NULL CHECK (value BETWEEN 2 AND 5),
    date          TEXT NOT NULL,
    comment       TEXT NOT NULL DEFAULT '',
    created_at    TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (student_id) REFERENCES students (id) ON DELETE CASCADE,
    FOREIGN KEY (discipline_id) REFERENCES disciplines (id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_students_group ON students (group_id);
CREATE INDEX IF NOT EXISTS idx_grades_student ON grades (student_id);
CREATE INDEX IF NOT EXISTS idx_grades_discipline ON grades (discipline_id);
CREATE INDEX IF NOT EXISTS idx_grades_date ON grades (date);
"""


class DatabaseError(RuntimeError):
    """Ошибка выполнения операции с базой данных."""


class NotFoundError(LookupError):
    """Запрошенная запись не найдена."""


class DatabaseManager:
    """Подключение к SQLite и набор CRUD-операций."""

    STUDENT_SORTS = {
        "full_name": "s.full_name",
        "group_name": "g.name",
        "record_book": "s.record_book",
        "average": "average",
    }
    DISCIPLINE_SORTS = {
        "name": "d.name",
        "teacher": "d.teacher",
        "credits": "d.credits",
        "average": "average",
    }
    GRADE_SORTS = {
        "date": "gr.date",
        "value": "gr.value",
        "student": "s.full_name",
        "discipline": "d.name",
    }

    def __init__(self, db_path: str | Path = "data/university.db") -> None:
        self.db_path = str(db_path)
        if self.db_path != ":memory:":
            Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        self.connection = sqlite3.connect(self.db_path)
        self.connection.row_factory = sqlite3.Row
        self.connection.execute("PRAGMA foreign_keys = ON")
        self.initialize()

    def initialize(self) -> None:
        """Создаёт таблицы и индексы, если их ещё нет."""
        self.connection.executescript(SCHEMA)
        self.connection.commit()

    @contextmanager
    def transaction(self) -> Iterator[sqlite3.Connection]:
        """Транзакция с автоматическим откатом при ошибке."""
        try:
            yield self.connection
            self.connection.commit()
        except Exception:
            self.connection.rollback()
            raise

    def close(self) -> None:
        self.connection.close()

    def __enter__(self) -> "DatabaseManager":
        return self

    def __exit__(self, *_args: object) -> None:
        self.close()

    # ------------------------------------------------------------------
    # Группы
    # ------------------------------------------------------------------
    def get_or_create_group(self, name: str, course: int = 1, faculty: str = "") -> int:
        row = self.connection.execute(
            "SELECT id FROM groups WHERE name = ?", (name,)
        ).fetchone()
        if row:
            return int(row["id"])
        try:
            with self.transaction() as connection:
                cursor = connection.execute(
                    "INSERT INTO groups (name, course, faculty) VALUES (?, ?, ?)",
                    (name, course, faculty),
                )
                return int(cursor.lastrowid)
        except sqlite3.IntegrityError as error:
            raise DatabaseError("Не удалось создать учебную группу.") from error

    def list_groups(self) -> list[dict]:
        rows = self.connection.execute(
            "SELECT id, name, course, faculty FROM groups ORDER BY name"
        ).fetchall()
        return [dict(row) for row in rows]

    # ------------------------------------------------------------------
    # Студенты
    # ------------------------------------------------------------------
    def add_student(self, student: Student) -> int:
        student.validate()
        group_id = self.get_or_create_group(student.group_name)
        try:
            with self.transaction() as connection:
                cursor = connection.execute(
                    """
                    INSERT INTO students (full_name, group_id, record_book, email)
                    VALUES (?, ?, ?, ?)
                    """,
                    (student.full_name, group_id, student.record_book, student.email),
                )
                return int(cursor.lastrowid)
        except sqlite3.IntegrityError as error:
            raise DatabaseError(
                "Студент с таким номером зачётной книжки уже существует."
            ) from error

    def update_student(self, student: Student) -> None:
        if student.id is None:
            raise DatabaseError("Не указан идентификатор студента.")
        student.validate()
        group_id = self.get_or_create_group(student.group_name)
        try:
            with self.transaction() as connection:
                cursor = connection.execute(
                    """
                    UPDATE students
                       SET full_name = ?, group_id = ?, record_book = ?, email = ?
                     WHERE id = ?
                    """,
                    (
                        student.full_name,
                        group_id,
                        student.record_book,
                        student.email,
                        student.id,
                    ),
                )
                if cursor.rowcount == 0:
                    raise NotFoundError("Студент не найден.")
        except sqlite3.IntegrityError as error:
            raise DatabaseError(
                "Не удалось сохранить студента: проверьте уникальность зачётной книжки."
            ) from error

    def delete_student(self, student_id: int) -> None:
        with self.transaction() as connection:
            cursor = connection.execute("DELETE FROM students WHERE id = ?", (student_id,))
            if cursor.rowcount == 0:
                raise NotFoundError("Студент не найден.")

    def get_student(self, student_id: int) -> dict | None:
        row = self.connection.execute(
            """
            SELECT s.id, s.full_name, g.name AS group_name, s.record_book,
                   s.email, s.created_at
              FROM students s
              JOIN groups g ON g.id = s.group_id
             WHERE s.id = ?
            """,
            (student_id,),
        ).fetchone()
        return dict(row) if row else None

    def list_students(
        self,
        search: str = "",
        group_name: str = "",
        sort_by: str = "full_name",
        descending: bool = False,
    ) -> list[dict]:
        order_column = self.STUDENT_SORTS.get(sort_by, "s.full_name")
        direction = "DESC" if descending else "ASC"
        conditions = ["1 = 1"]
        parameters: list[object] = []
        if search.strip():
            conditions.append(
                "(s.full_name LIKE ? OR s.record_book LIKE ? OR g.name LIKE ?)"
            )
            pattern = f"%{search.strip()}%"
            parameters.extend([pattern, pattern, pattern])
        if group_name:
            conditions.append("g.name = ?")
            parameters.append(group_name)
        query = f"""
            SELECT s.id, s.full_name, g.name AS group_name, s.record_book,
                   s.email, ROUND(AVG(gr.value), 2) AS average
              FROM students s
              JOIN groups g ON g.id = s.group_id
              LEFT JOIN grades gr ON gr.student_id = s.id
             WHERE {' AND '.join(conditions)}
             GROUP BY s.id
             ORDER BY {order_column} {direction}
        """
        rows = self.connection.execute(query, parameters).fetchall()
        return [dict(row) for row in rows]

    # ------------------------------------------------------------------
    # Дисциплины
    # ------------------------------------------------------------------
    def add_discipline(self, discipline: Discipline) -> int:
        discipline.validate()
        try:
            with self.transaction() as connection:
                cursor = connection.execute(
                    "INSERT INTO disciplines (name, teacher, credits) VALUES (?, ?, ?)",
                    (discipline.name, discipline.teacher, discipline.credits),
                )
                return int(cursor.lastrowid)
        except sqlite3.IntegrityError as error:
            raise DatabaseError("Дисциплина с таким названием уже существует.") from error

    def update_discipline(self, discipline: Discipline) -> None:
        if discipline.id is None:
            raise DatabaseError("Не указан идентификатор дисциплины.")
        discipline.validate()
        try:
            with self.transaction() as connection:
                cursor = connection.execute(
                    "UPDATE disciplines SET name = ?, teacher = ?, credits = ? WHERE id = ?",
                    (
                        discipline.name,
                        discipline.teacher,
                        discipline.credits,
                        discipline.id,
                    ),
                )
                if cursor.rowcount == 0:
                    raise NotFoundError("Дисциплина не найдена.")
        except sqlite3.IntegrityError as error:
            raise DatabaseError("Дисциплина с таким названием уже существует.") from error

    def delete_discipline(self, discipline_id: int) -> None:
        with self.transaction() as connection:
            cursor = connection.execute(
                "DELETE FROM disciplines WHERE id = ?", (discipline_id,)
            )
            if cursor.rowcount == 0:
                raise NotFoundError("Дисциплина не найдена.")

    def get_discipline(self, discipline_id: int) -> dict | None:
        row = self.connection.execute(
            "SELECT id, name, teacher, credits FROM disciplines WHERE id = ?",
            (discipline_id,),
        ).fetchone()
        return dict(row) if row else None

    def list_disciplines(
        self,
        search: str = "",
        sort_by: str = "name",
        descending: bool = False,
    ) -> list[dict]:
        order_column = self.DISCIPLINE_SORTS.get(sort_by, "d.name")
        direction = "DESC" if descending else "ASC"
        condition = "1 = 1"
        parameters: list[object] = []
        if search.strip():
            condition = "(d.name LIKE ? OR d.teacher LIKE ?)"
            pattern = f"%{search.strip()}%"
            parameters.extend([pattern, pattern])
        query = f"""
            SELECT d.id, d.name, d.teacher, d.credits,
                   ROUND(AVG(gr.value), 2) AS average,
                   COUNT(gr.id) AS grades_count
              FROM disciplines d
              LEFT JOIN grades gr ON gr.discipline_id = d.id
             WHERE {condition}
             GROUP BY d.id
             ORDER BY {order_column} {direction}
        """
        rows = self.connection.execute(query, parameters).fetchall()
        return [dict(row) for row in rows]

    # ------------------------------------------------------------------
    # Оценки
    # ------------------------------------------------------------------
    def add_grade(self, grade: Grade) -> int:
        grade.validate()
        try:
            with self.transaction() as connection:
                cursor = connection.execute(
                    """
                    INSERT INTO grades (student_id, discipline_id, value, date, comment)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        grade.student_id,
                        grade.discipline_id,
                        grade.value,
                        grade.date,
                        grade.comment,
                    ),
                )
                return int(cursor.lastrowid)
        except sqlite3.IntegrityError as error:
            raise DatabaseError(
                "Не удалось сохранить оценку: проверьте студента и дисциплину."
            ) from error

    def update_grade(self, grade: Grade) -> None:
        if grade.id is None:
            raise DatabaseError("Не указан идентификатор оценки.")
        grade.validate()
        try:
            with self.transaction() as connection:
                cursor = connection.execute(
                    """
                    UPDATE grades
                       SET student_id = ?, discipline_id = ?, value = ?,
                           date = ?, comment = ?
                     WHERE id = ?
                    """,
                    (
                        grade.student_id,
                        grade.discipline_id,
                        grade.value,
                        grade.date,
                        grade.comment,
                        grade.id,
                    ),
                )
                if cursor.rowcount == 0:
                    raise NotFoundError("Оценка не найдена.")
        except sqlite3.IntegrityError as error:
            raise DatabaseError("Не удалось изменить оценку.") from error

    def delete_grade(self, grade_id: int) -> None:
        with self.transaction() as connection:
            cursor = connection.execute("DELETE FROM grades WHERE id = ?", (grade_id,))
            if cursor.rowcount == 0:
                raise NotFoundError("Оценка не найдена.")

    def get_grade(self, grade_id: int) -> dict | None:
        row = self.connection.execute(
            """
            SELECT gr.id, gr.student_id, gr.discipline_id, gr.value,
                   gr.date, gr.comment, s.full_name, d.name AS discipline_name
              FROM grades gr
              JOIN students s ON s.id = gr.student_id
              JOIN disciplines d ON d.id = gr.discipline_id
             WHERE gr.id = ?
            """,
            (grade_id,),
        ).fetchone()
        return dict(row) if row else None

    def list_grades(
        self,
        student_id: int | None = None,
        discipline_id: int | None = None,
        search: str = "",
        sort_by: str = "date",
        descending: bool = True,
    ) -> list[dict]:
        order_column = self.GRADE_SORTS.get(sort_by, "gr.date")
        direction = "DESC" if descending else "ASC"
        conditions = ["1 = 1"]
        parameters: list[object] = []
        if student_id is not None:
            conditions.append("gr.student_id = ?")
            parameters.append(student_id)
        if discipline_id is not None:
            conditions.append("gr.discipline_id = ?")
            parameters.append(discipline_id)
        if search.strip():
            conditions.append(
                "(s.full_name LIKE ? OR d.name LIKE ? OR gr.comment LIKE ?)"
            )
            pattern = f"%{search.strip()}%"
            parameters.extend([pattern, pattern, pattern])
        query = f"""
            SELECT gr.id, gr.student_id, gr.discipline_id, gr.value, gr.date,
                   gr.comment, s.full_name AS student_name,
                   d.name AS discipline_name
              FROM grades gr
              JOIN students s ON s.id = gr.student_id
              JOIN disciplines d ON d.id = gr.discipline_id
             WHERE {' AND '.join(conditions)}
             ORDER BY {order_column} {direction}, gr.id DESC
        """
        rows = self.connection.execute(query, parameters).fetchall()
        return [dict(row) for row in rows]

    # ------------------------------------------------------------------
    # Аналитика
    # ------------------------------------------------------------------
    def student_average(self, student_id: int) -> float | None:
        row = self.connection.execute(
            "SELECT ROUND(AVG(value), 2) AS average FROM grades WHERE student_id = ?",
            (student_id,),
        ).fetchone()
        return float(row["average"]) if row and row["average"] is not None else None

    def discipline_average(self, discipline_id: int) -> float | None:
        row = self.connection.execute(
            "SELECT ROUND(AVG(value), 2) AS average FROM grades WHERE discipline_id = ?",
            (discipline_id,),
        ).fetchone()
        return float(row["average"]) if row and row["average"] is not None else None

    def ranking(self, limit: int | None = None) -> list[dict]:
        query = """
            SELECT s.id, s.full_name, g.name AS group_name,
                   ROUND(AVG(gr.value), 2) AS average,
                   COUNT(gr.id) AS grades_count
              FROM students s
              JOIN groups g ON g.id = s.group_id
              JOIN grades gr ON gr.student_id = s.id
             GROUP BY s.id
             ORDER BY average DESC, s.full_name ASC
        """
        parameters: tuple[object, ...] = ()
        if limit is not None:
            query += " LIMIT ?"
            parameters = (limit,)
        rows = self.connection.execute(query, parameters).fetchall()
        return [dict(row) for row in rows]

    def debtors(self, threshold: float = 3.0) -> list[dict]:
        rows = self.connection.execute(
            """
            SELECT s.id, s.full_name, g.name AS group_name,
                   ROUND(AVG(gr.value), 2) AS average,
                   SUM(CASE WHEN gr.value = 2 THEN 1 ELSE 0 END) AS twos
              FROM students s
              JOIN groups g ON g.id = s.group_id
              JOIN grades gr ON gr.student_id = s.id
             GROUP BY s.id
            HAVING AVG(gr.value) < ? OR SUM(CASE WHEN gr.value = 2 THEN 1 ELSE 0 END) > 0
             ORDER BY average ASC, s.full_name ASC
            """,
            (threshold,),
        ).fetchall()
        return [dict(row) for row in rows]

    def grade_distribution(self) -> dict[int, int]:
        rows = self.connection.execute(
            "SELECT value, COUNT(*) AS amount FROM grades GROUP BY value ORDER BY value"
        ).fetchall()
        return {int(row["value"]): int(row["amount"]) for row in rows}

    def summary(self) -> dict:
        students = self.connection.execute("SELECT COUNT(*) AS n FROM students").fetchone()
        disciplines = self.connection.execute(
            "SELECT COUNT(*) AS n FROM disciplines"
        ).fetchone()
        grades = self.connection.execute("SELECT COUNT(*) AS n FROM grades").fetchone()
        average = self.connection.execute(
            "SELECT ROUND(AVG(value), 2) AS n FROM grades"
        ).fetchone()
        return {
            "students": int(students["n"]),
            "disciplines": int(disciplines["n"]),
            "grades": int(grades["n"]),
            "average": float(average["n"]) if average["n"] is not None else 0.0,
        }

    def student_transcript(self, student_id: int) -> list[dict]:
        rows = self.connection.execute(
            """
            SELECT d.name AS discipline_name, d.teacher,
                   ROUND(AVG(gr.value), 2) AS average,
                   COUNT(gr.id) AS grades_count,
                   MIN(gr.value) AS min_value,
                   MAX(gr.value) AS max_value
              FROM grades gr
              JOIN disciplines d ON d.id = gr.discipline_id
             WHERE gr.student_id = ?
             GROUP BY d.id
             ORDER BY d.name
            """,
            (student_id,),
        ).fetchall()
        return [dict(row) for row in rows]
