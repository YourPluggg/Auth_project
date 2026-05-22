#!/usr/bin/env python
"""
Точка входа для управления Django-проектом через командную строку.

Примеры использования:
    python manage.py runserver        — запустить dev-сервер
    python manage.py migrate          — применить миграции к БД
    python manage.py seed_data        — заполнить БД тестовыми данными
    python manage.py createsuperuser  — создать суперпользователя
"""

import os
import sys


def main():
    # Указываем где искать настройки проекта.
    # Если переменная уже задана не перезаписываем.
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from exc

    # Передаём аргументы командной строки в Django
    execute_from_command_line(sys.argv)


if __name__ == '__main__':
    main()
