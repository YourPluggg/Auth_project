"""
Маршруты управления профилем.

Итоговые URL:
  GET    /api/users/me/ — получить свой профиль
  PATCH  /api/users/me/ — обновить своё ФИО
  DELETE /api/users/me/ — деактивировать свой аккаунт
"""

from django.urls import path
from apps.users.views.user_views import MeView

urlpatterns = [
    path('me/', MeView.as_view(), name='user-me'),
]
