#!/usr/bin/env python
"""
Django management script.

Используется для выполнения административных задач Django:
- Запуск сервера разработки
- Создание и применение миграций
- Создание суперпользователя
- Запуск тестов
- И другие команды управления проектом
"""
import os
import sys


def main() -> None:
    """
    Главная функция для выполнения команд Django.

    Устанавливает модуль настроек и выполняет команду из командной строки.
    """
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Make sure it's installed and available on your PYTHONPATH environment variable."
        ) from exc
    execute_from_command_line(sys.argv)


if __name__ == "__main__":
    main()

