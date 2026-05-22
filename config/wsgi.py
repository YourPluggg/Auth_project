"""
Точка входа для WSGI-совместимых серверов.

WSGI (Web Server Gateway Interface) — стандартный протокол
взаимодействия между Python-приложением и веб-сервером (nginx, Apache).

Данный файл для развёртывания, напрямую не используется
"""

import os
from django.core.wsgi import get_wsgi_application

# Указываем Django где настройки — на случай если переменная не задана снаружи
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

# application — это WSGI-callable, который сервер будет вызывать при каждом запросе
application = get_wsgi_application()
