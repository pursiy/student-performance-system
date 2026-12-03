"""Точка входа в приложение."""

from __future__ import annotations

import argparse
from pathlib import Path

from app.ui import run


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Система учёта успеваемости студентов"
    )
    parser.add_argument(
        "--db",
        default=None,
        help="Путь к файлу базы данных SQLite",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    default_path = Path(__file__).resolve().parent / "data" / "university.db"
    run(args.db or default_path)


if __name__ == "__main__":
    main()
