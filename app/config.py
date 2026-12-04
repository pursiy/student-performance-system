"""Настройки подключения к серверу MySQL.

Параметры читаются из переменных окружения. Для локального запуска
удобно хранить их в файле `.env` в корне проекта: этот файл не попадает
в Git, а рядом лежит пример `.env.example`.

Переменные:
    MYSQL_HOST, MYSQL_PORT, MYSQL_USER, MYSQL_PASSWORD, MYSQL_DATABASE
"""

from __future__ import annotations

import os
from dataclasses import dataclass, replace
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
ENV_FILE = PROJECT_ROOT / ".env"


def load_dotenv(path: Path = ENV_FILE) -> None:
    """Загружает простые пары KEY=VALUE из `.env`, не переопределяя окружение."""
    if not path.exists():
        return
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


@dataclass(frozen=True, slots=True)
class MySQLConfig:
    """Параметры подключения к базе данных MySQL."""

    host: str = "localhost"
    port: int = 3306
    user: str = "student_app"
    password: str = ""
    database: str = "student_performance"
    charset: str = "utf8mb4"

    @classmethod
    def from_env(cls) -> "MySQLConfig":
        load_dotenv()
        try:
            port = int(os.environ.get("MYSQL_PORT", "3306"))
        except ValueError as error:
            raise ValueError("Переменная MYSQL_PORT должна быть числом.") from error
        return cls(
            host=os.environ.get("MYSQL_HOST", "localhost"),
            port=port,
            user=os.environ.get("MYSQL_USER", "student_app"),
            password=os.environ.get("MYSQL_PASSWORD", ""),
            database=os.environ.get("MYSQL_DATABASE", "student_performance"),
        )

    def with_database(self, database: str) -> "MySQLConfig":
        """Возвращает копию настроек с другим именем базы данных."""
        return replace(self, database=database)

    def connection_kwargs(self, include_database: bool = True) -> dict:
        """Параметры для mysql.connector.connect()."""
        kwargs = {
            "host": self.host,
            "port": self.port,
            "user": self.user,
            "password": self.password,
            "charset": self.charset,
            "use_unicode": True,
            "autocommit": False,
        }
        if include_database:
            kwargs["database"] = self.database
        return kwargs


__all__ = ["MySQLConfig", "load_dotenv", "PROJECT_ROOT", "ENV_FILE"]
