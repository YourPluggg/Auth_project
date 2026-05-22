"""
Маршруты аутентификации.

Итоговые URL:
  POST /api/auth/register/ — регистрация
  POST /api/auth/login/    — вход
  POST /api/auth/logout/   — выход
  POST /api/auth/refresh/  — обновление access токена
"""

from django.urls import path
from apps.users.views.auth_views import RegisterView, LoginView, LogoutView, RefreshTokenView

urlpatterns = [
    path('register/', RegisterView.as_view(), name='auth-register'),
    path('login/', LoginView.as_view(), name='auth-login'),
    path('logout/', LogoutView.as_view(), name='auth-logout'),
    path('refresh/', RefreshTokenView.as_view(), name='auth-refresh'),
]
