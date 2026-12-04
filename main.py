"""Точка входа в приложение."""

from __future__ import annotations

import argparse

from app.ui import run


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Система учёта успеваемости студентов"
    )
    parser.add_argument(
        "--database",
        default=None,
        help="Имя базы данных MySQL (по умолчанию из переменной MYSQL_DATABASE)",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    run(args.database)


if __name__ == "__main__":
    main()
