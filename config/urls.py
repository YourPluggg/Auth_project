"""
Главный роутер проекта .

Итоговая карта маршрутов:
    /api/auth/register/          → RegisterView
    /api/auth/login/             → LoginView
    /api/auth/logout/            → LogoutView
    /api/auth/refresh/           → RefreshTokenView
    /api/users/me/               → MeView (GET/PATCH/DELETE)
    /api/admin/roles/            → RoleListCreateView
    /api/admin/roles/<id>/       → RoleDetailView
    /api/admin/permissions/      → PermissionListCreateView
    ...и т.д.
    /api/products/               → ProductListView
    /api/orders/                 → OrderListView
"""

from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    # Встроенная admin-панель Django (полезна для отладки)
    path('admin/', admin.site.urls),

    # Аутентификация
    path('api/auth/', include('apps.users.urls.auth_urls')),

    # Профиль текущего пользователя
    path('api/users/', include('apps.users.urls.user_urls')),

    # Управление ролями и правами (только для администраторов)
    path('api/admin/', include('apps.access_control.urls')),

    # Бизнес-ресурсы (продукты и заказы - моки для БД)
    path('api/', include('apps.business.urls')),
]
