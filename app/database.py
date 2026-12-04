"""Слой работы с базой данных MySQL.

Класс DatabaseManager инкапсулирует подключение, схему и все SQL-запросы.
Остальные части приложения не работают с mysql.connector напрямую.
"""

from __future__ import annotations

import re
from contextlib import contextmanager
from datetime import date, datetime
from typing import Iterator

import mysql.connector
from mysql.connector import errorcode
from mysql.connector.constants import ClientFlag

from .config import MySQLConfig
from .models import Discipline, Grade, Student

SCHEMA_STATEMENTS = [
    """
    CREATE TABLE IF NOT EXISTS `groups` (
        id      INT AUTO_INCREMENT PRIMARY KEY,
        name    VARCHAR(30) NOT NULL UNIQUE,
        course  TINYINT NOT NULL DEFAULT 1,
        faculty VARCHAR(200) NOT NULL DEFAULT '',
        CONSTRAINT chk_groups_course CHECK (course BETWEEN 1 AND 4)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS students (
        id          INT AUTO_INCREMENT PRIMARY KEY,
        full_name   VARCHAR(120) NOT NULL,
        group_id    INT NOT NULL,
        record_book VARCHAR(20) NOT NULL UNIQUE,
        email       VARCHAR(120) NOT NULL DEFAULT '',
        created_at  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
        KEY idx_students_group (group_id),
        CONSTRAINT fk_students_group
            FOREIGN KEY (group_id) REFERENCES `groups` (id)
            ON DELETE RESTRICT ON UPDATE CASCADE
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS disciplines (
        id      INT AUTO_INCREMENT PRIMARY KEY,
        name    VARCHAR(120) NOT NULL UNIQUE,
        teacher VARCHAR(120) NOT NULL,
        credits TINYINT NOT NULL DEFAULT 1,
        CONSTRAINT chk_disciplines_credits CHECK (credits BETWEEN 1 AND 10)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS grades (
        id            INT AUTO_INCREMENT PRIMARY KEY,
        student_id    INT NOT NULL,
        discipline_id INT NOT NULL,
        value         TINYINT NOT NULL,
        date          DATE NOT NULL,
        comment       VARCHAR(250) NOT NULL DEFAULT '',
        created_at    DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
        KEY idx_grades_student (student_id),
        KEY idx_grades_discipline (discipline_id),
        KEY idx_grades_date (date),
        CONSTRAINT chk_grades_value CHECK (value BETWEEN 2 AND 5),
        CONSTRAINT fk_grades_student
            FOREIGN KEY (student_id) REFERENCES students (id)
            ON DELETE CASCADE ON UPDATE CASCADE,
        CONSTRAINT fk_grades_discipline
            FOREIGN KEY (discipline_id) REFERENCES disciplines (id)
            ON DELETE CASCADE ON UPDATE CASCADE
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
]

TABLE_NAMES = ("grades", "students", "disciplines", "groups")


class DatabaseError(RuntimeError):
    """Ошибка выполнения операции с базой данных."""


class NotFoundError(LookupError):
    """Запрошенная запись не найдена."""


class DatabaseManager:
    """Подключение к MySQL и набор CRUD-операций."""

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

    def __init__(
        self,
        database: str | None = None,
        config: MySQLConfig | None = None,
    ) -> None:
        self.config = config or MySQLConfig.from_env()
        if database:
            self.config = self.config.with_database(database)
        self.connection = self._connect()
        self.initialize()

    # ------------------------------------------------------------------
    # Подключение и схема
    # ------------------------------------------------------------------
    def _connect(self) -> mysql.connector.MySQLConnection:
        kwargs = self.config.connection_kwargs()
        kwargs["client_flags"] = [ClientFlag.FOUND_ROWS]
        try:
            return mysql.connector.connect(**kwargs)
        except mysql.connector.Error as error:
            if error.errno == errorcode.ER_BAD_DB_ERROR:
                self._create_database()
                return mysql.connector.connect(**kwargs)
            raise DatabaseError(self._connection_message(error)) from error

    def _create_database(self) -> None:
        name = self.config.database
        if not re.fullmatch(r"[A-Za-z0-9_]+", name):
            raise DatabaseError(
                "Имя базы данных может содержать только латинские буквы, "
                "цифры и символ подчёркивания."
            )
        kwargs = self.config.connection_kwargs(include_database=False)
        try:
            connection = mysql.connector.connect(**kwargs)
        except mysql.connector.Error as error:
            raise DatabaseError(self._connection_message(error)) from error
        try:
            cursor = connection.cursor()
            cursor.execute(
                f"CREATE DATABASE IF NOT EXISTS `{name}` "
                "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            )
            connection.commit()
            cursor.close()
        finally:
            connection.close()

    @staticmethod
    def _connection_message(error: mysql.connector.Error) -> str:
        if error.errno == errorcode.ER_ACCESS_DENIED_ERROR:
            return (
                "Не удалось подключиться к MySQL: проверьте пользователя "
                "и пароль в файле .env."
            )
        if error.errno in (errorcode.CR_CONN_HOST_ERROR, 2003):
            return (
                "Не удалось подключиться к MySQL: проверьте, что сервер "
                "запущен и доступен на указанном порту."
            )
        return f"Ошибка подключения к MySQL: {error}"

    def initialize(self) -> None:
        """Создаёт таблицы и индексы, если их ещё нет."""
        try:
            cursor = self.connection.cursor()
            for statement in SCHEMA_STATEMENTS:
                cursor.execute(statement)
            cursor.close()
            self.connection.commit()
        except mysql.connector.Error as error:
            raise DatabaseError(f"Не удалось создать схему базы данных: {error}") from error

    def reset(self) -> None:
        """Удаляет таблицы и создаёт их заново (используется в seed и тестах)."""
        cursor = self.connection.cursor()
        try:
            cursor.execute("SET FOREIGN_KEY_CHECKS = 0")
            for table in TABLE_NAMES:
                cursor.execute(f"DROP TABLE IF EXISTS `{table}`")
            cursor.execute("SET FOREIGN_KEY_CHECKS = 1")
            self.connection.commit()
        finally:
            cursor.close()
        self.initialize()

    def table_names(self) -> set[str]:
        """Возвращает имена таблиц текущей базы данных."""
        rows = self._fetchall(
            "SELECT table_name AS name FROM information_schema.tables "
            "WHERE table_schema = %s",
            (self.config.database,),
        )
        return {str(row["name"]) for row in rows}

    @contextmanager
    def transaction(self) -> Iterator[mysql.connector.cursor.MySQLCursor]:
        """Транзакция с автоматическим откатом при ошибке."""
        cursor = self.connection.cursor()
        try:
            yield cursor
            self.connection.commit()
        except Exception:
            self.connection.rollback()
            raise
        finally:
            cursor.close()

    def close(self) -> None:
        if self.connection is not None and self.connection.is_connected():
            self.connection.close()

    def __enter__(self) -> "DatabaseManager":
        return self

    def __exit__(self, *_args: object) -> None:
        self.close()

    # ------------------------------------------------------------------
    # Вспомогательные методы выполнения запросов
    # ------------------------------------------------------------------
    @staticmethod
    def _normalize(row: dict | None) -> dict | None:
        """Преобразует дату и время в строки для единообразного вывода."""
        if row is None:
            return None
        for key, value in row.items():
            if isinstance(value, datetime):
                row[key] = value.isoformat(sep=" ")
            elif isinstance(value, date):
                row[key] = value.isoformat()
        return row

    def _fetchone(self, sql: str, params: tuple = ()) -> dict | None:
        cursor = self.connection.cursor(dictionary=True)
        try:
            cursor.execute(sql, params)
            return self._normalize(cursor.fetchone())
        finally:
            cursor.close()

    def _fetchall(self, sql: str, params: tuple = ()) -> list[dict]:
        cursor = self.connection.cursor(dictionary=True)
        try:
            cursor.execute(sql, params)
            return [self._normalize(row) for row in cursor.fetchall()]
        finally:
            cursor.close()

    # ------------------------------------------------------------------
    # Группы
    # ------------------------------------------------------------------
    def get_or_create_group(self, name: str, course: int = 1, faculty: str = "") -> int:
        row = self._fetchone("SELECT id FROM `groups` WHERE name = %s", (name,))
        if row:
            return int(row["id"])
        try:
            with self.transaction() as cursor:
                cursor.execute(
                    "INSERT INTO `groups` (name, course, faculty) "
                    "VALUES (%s, %s, %s)",
                    (name, course, faculty),
                )
                return int(cursor.lastrowid)
        except mysql.connector.IntegrityError as error:
            # Группу мог создать параллельный запрос — пробуем прочитать её.
            row = self._fetchone("SELECT id FROM `groups` WHERE name = %s", (name,))
            if row:
                return int(row["id"])
            raise DatabaseError("Не удалось создать учебную группу.") from error

    def list_groups(self) -> list[dict]:
        return self._fetchall(
            "SELECT id, name, course, faculty FROM `groups` ORDER BY name"
        )

    # ------------------------------------------------------------------
    # Студенты
    # ------------------------------------------------------------------
    def add_student(self, student: Student) -> int:
        student.validate()
        group_id = self.get_or_create_group(student.group_name)
        try:
            with self.transaction() as cursor:
                cursor.execute(
                    """
                    INSERT INTO students (full_name, group_id, record_book, email)
                    VALUES (%s, %s, %s, %s)
                    """,
                    (student.full_name, group_id, student.record_book, student.email),
                )
                return int(cursor.lastrowid)
        except mysql.connector.IntegrityError as error:
            raise DatabaseError(
                "Студент с таким номером зачётной книжки уже существует."
            ) from error

    def update_student(self, student: Student) -> None:
        if student.id is None:
            raise DatabaseError("Не указан идентификатор студента.")
        student.validate()
        group_id = self.get_or_create_group(student.group_name)
        try:
            with self.transaction() as cursor:
                cursor.execute(
                    """
                    UPDATE students
                       SET full_name = %s, group_id = %s,
                           record_book = %s, email = %s
                     WHERE id = %s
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
        except mysql.connector.IntegrityError as error:
            raise DatabaseError(
                "Не удалось сохранить студента: проверьте уникальность зачётной книжки."
            ) from error

    def delete_student(self, student_id: int) -> None:
        with self.transaction() as cursor:
            cursor.execute("DELETE FROM students WHERE id = %s", (student_id,))
            if cursor.rowcount == 0:
                raise NotFoundError("Студент не найден.")

    def get_student(self, student_id: int) -> dict | None:
        return self._fetchone(
            """
            SELECT s.id, s.full_name, g.name AS group_name, s.record_book,
                   s.email, s.created_at
              FROM students s
              JOIN `groups` g ON g.id = s.group_id
             WHERE s.id = %s
            """,
            (student_id,),
        )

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
                "(s.full_name LIKE %s OR s.record_book LIKE %s OR g.name LIKE %s)"
            )
            pattern = f"%{search.strip()}%"
            parameters.extend([pattern, pattern, pattern])
        if group_name:
            conditions.append("g.name = %s")
            parameters.append(group_name)
        query = f"""
            SELECT s.id, s.full_name, g.name AS group_name, s.record_book,
                   s.email, ROUND(AVG(gr.value), 2) AS average
              FROM students s
              JOIN `groups` g ON g.id = s.group_id
              LEFT JOIN grades gr ON gr.student_id = s.id
             WHERE {' AND '.join(conditions)}
             GROUP BY s.id, s.full_name, g.name, s.record_book, s.email
             ORDER BY {order_column} {direction}
        """
        return self._fetchall(query, tuple(parameters))

    # ------------------------------------------------------------------
    # Дисциплины
    # ------------------------------------------------------------------
    def add_discipline(self, discipline: Discipline) -> int:
        discipline.validate()
        try:
            with self.transaction() as cursor:
                cursor.execute(
                    "INSERT INTO disciplines (name, teacher, credits) "
                    "VALUES (%s, %s, %s)",
                    (discipline.name, discipline.teacher, discipline.credits),
                )
                return int(cursor.lastrowid)
        except mysql.connector.IntegrityError as error:
            raise DatabaseError("Дисциплина с таким названием уже существует.") from error

    def update_discipline(self, discipline: Discipline) -> None:
        if discipline.id is None:
            raise DatabaseError("Не указан идентификатор дисциплины.")
        discipline.validate()
        try:
            with self.transaction() as cursor:
                cursor.execute(
                    "UPDATE disciplines SET name = %s, teacher = %s, credits = %s "
                    "WHERE id = %s",
                    (
                        discipline.name,
                        discipline.teacher,
                        discipline.credits,
                        discipline.id,
                    ),
                )
                if cursor.rowcount == 0:
                    raise NotFoundError("Дисциплина не найдена.")
        except mysql.connector.IntegrityError as error:
            raise DatabaseError("Дисциплина с таким названием уже существует.") from error

    def delete_discipline(self, discipline_id: int) -> None:
        with self.transaction() as cursor:
            cursor.execute(
                "DELETE FROM disciplines WHERE id = %s", (discipline_id,)
            )
            if cursor.rowcount == 0:
                raise NotFoundError("Дисциплина не найдена.")

    def get_discipline(self, discipline_id: int) -> dict | None:
        return self._fetchone(
            "SELECT id, name, teacher, credits FROM disciplines WHERE id = %s",
            (discipline_id,),
        )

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
            condition = "(d.name LIKE %s OR d.teacher LIKE %s)"
            pattern = f"%{search.strip()}%"
            parameters.extend([pattern, pattern])
        query = f"""
            SELECT d.id, d.name, d.teacher, d.credits,
                   ROUND(AVG(gr.value), 2) AS average,
                   COUNT(gr.id) AS grades_count
              FROM disciplines d
              LEFT JOIN grades gr ON gr.discipline_id = d.id
             WHERE {condition}
             GROUP BY d.id, d.name, d.teacher, d.credits
             ORDER BY {order_column} {direction}
        """
        return self._fetchall(query, tuple(parameters))

    # ------------------------------------------------------------------
    # Оценки
    # ------------------------------------------------------------------
    def add_grade(self, grade: Grade) -> int:
        grade.validate()
        try:
            with self.transaction() as cursor:
                cursor.execute(
                    """
                    INSERT INTO grades (student_id, discipline_id, value, date, comment)
                    VALUES (%s, %s, %s, %s, %s)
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
        except mysql.connector.IntegrityError as error:
            raise DatabaseError(
                "Не удалось сохранить оценку: проверьте студента и дисциплину."
            ) from error

    def update_grade(self, grade: Grade) -> None:
        if grade.id is None:
            raise DatabaseError("Не указан идентификатор оценки.")
        grade.validate()
        try:
            with self.transaction() as cursor:
                cursor.execute(
                    """
                    UPDATE grades
                       SET student_id = %s, discipline_id = %s, value = %s,
                           date = %s, comment = %s
                     WHERE id = %s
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
        except mysql.connector.IntegrityError as error:
            raise DatabaseError("Не удалось изменить оценку.") from error

    def delete_grade(self, grade_id: int) -> None:
        with self.transaction() as cursor:
            cursor.execute("DELETE FROM grades WHERE id = %s", (grade_id,))
            if cursor.rowcount == 0:
                raise NotFoundError("Оценка не найдена.")

    def get_grade(self, grade_id: int) -> dict | None:
        return self._fetchone(
            """
            SELECT gr.id, gr.student_id, gr.discipline_id, gr.value,
                   gr.date, gr.comment, s.full_name, d.name AS discipline_name
              FROM grades gr
              JOIN students s ON s.id = gr.student_id
              JOIN disciplines d ON d.id = gr.discipline_id
             WHERE gr.id = %s
            """,
            (grade_id,),
        )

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
            conditions.append("gr.student_id = %s")
            parameters.append(student_id)
        if discipline_id is not None:
            conditions.append("gr.discipline_id = %s")
            parameters.append(discipline_id)
        if search.strip():
            conditions.append(
                "(s.full_name LIKE %s OR d.name LIKE %s OR gr.comment LIKE %s)"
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
        return self._fetchall(query, tuple(parameters))

    # ------------------------------------------------------------------
    # Аналитика
    # ------------------------------------------------------------------
    def student_average(self, student_id: int) -> float | None:
        row = self._fetchone(
            "SELECT ROUND(AVG(value), 2) AS average "
            "FROM grades WHERE student_id = %s",
            (student_id,),
        )
        return float(row["average"]) if row and row["average"] is not None else None

    def discipline_average(self, discipline_id: int) -> float | None:
        row = self._fetchone(
            "SELECT ROUND(AVG(value), 2) AS average "
            "FROM grades WHERE discipline_id = %s",
            (discipline_id,),
        )
        return float(row["average"]) if row and row["average"] is not None else None

    def ranking(self, limit: int | None = None) -> list[dict]:
        query = """
            SELECT s.id, s.full_name, g.name AS group_name,
                   ROUND(AVG(gr.value), 2) AS average,
                   COUNT(gr.id) AS grades_count
              FROM students s
              JOIN `groups` g ON g.id = s.group_id
              JOIN grades gr ON gr.student_id = s.id
             GROUP BY s.id, s.full_name, g.name
             ORDER BY average DESC, s.full_name ASC
        """
        parameters: tuple[object, ...] = ()
        if limit is not None:
            query += " LIMIT %s"
            parameters = (limit,)
        return self._fetchall(query, parameters)

    def debtors(self, threshold: float = 3.0) -> list[dict]:
        return self._fetchall(
            """
            SELECT s.id, s.full_name, g.name AS group_name,
                   ROUND(AVG(gr.value), 2) AS average,
                   SUM(CASE WHEN gr.value = 2 THEN 1 ELSE 0 END) AS twos
              FROM students s
              JOIN `groups` g ON g.id = s.group_id
              JOIN grades gr ON gr.student_id = s.id
             GROUP BY s.id, s.full_name, g.name
            HAVING AVG(gr.value) < %s
                OR SUM(CASE WHEN gr.value = 2 THEN 1 ELSE 0 END) > 0
             ORDER BY average ASC, s.full_name ASC
            """,
            (threshold,),
        )

    def grade_distribution(self) -> dict[int, int]:
        rows = self._fetchall(
            "SELECT value, COUNT(*) AS amount FROM grades "
            "GROUP BY value ORDER BY value"
        )
        return {int(row["value"]): int(row["amount"]) for row in rows}

    def summary(self) -> dict:
        students = self._fetchone("SELECT COUNT(*) AS n FROM students")
        disciplines = self._fetchone("SELECT COUNT(*) AS n FROM disciplines")
        grades = self._fetchone("SELECT COUNT(*) AS n FROM grades")
        average = self._fetchone("SELECT ROUND(AVG(value), 2) AS n FROM grades")
        return {
            "students": int(students["n"]) if students else 0,
            "disciplines": int(disciplines["n"]) if disciplines else 0,
            "grades": int(grades["n"]) if grades else 0,
            "average": (
                float(average["n"])
                if average and average["n"] is not None
                else 0.0
            ),
        }

    def student_transcript(self, student_id: int) -> list[dict]:
        return self._fetchall(
            """
            SELECT d.name AS discipline_name, d.teacher,
                   ROUND(AVG(gr.value), 2) AS average,
                   COUNT(gr.id) AS grades_count,
                   MIN(gr.value) AS min_value,
                   MAX(gr.value) AS max_value
              FROM grades gr
              JOIN disciplines d ON d.id = gr.discipline_id
             WHERE gr.student_id = %s
             GROUP BY d.id, d.name, d.teacher
             ORDER BY d.name
            """,
            (student_id,),
        )
