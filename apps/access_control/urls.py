"""
Все маршруты требуют роли admin.

Итоговые URL:
  GET/POST    /api/admin/roles/                        — список ролей / создать роль
  GET/PUT/DEL /api/admin/roles/<pk>/                   — роль по ID
  POST/DEL    /api/admin/roles/<pk>/assign-user/       — назначить/снять роль у юзера
  POST/DEL    /api/admin/roles/<pk>/permissions/       — добавить/убрать право у роли
  GET/POST    /api/admin/permissions/                  — список прав / создать право
  GET/POST    /api/admin/resources/                    — список ресурсов / создать ресурс
  GET         /api/admin/users/                        — все пользователи с ролями
"""

from django.urls import path
from apps.access_control.views import (
    RoleListCreateView, RoleDetailView,
    AssignUserToRoleView, RolePermissionsView,
    PermissionListCreateView, ResourceListView,
    UserListView,
)

urlpatterns = [
    # Управление ролями
    path('roles/', RoleListCreateView.as_view(), name='admin-roles'),
    path('roles/<int:pk>/', RoleDetailView.as_view(), name='admin-role-detail'),

    # Управление членством в ролях
    path('roles/<int:pk>/assign-user/', AssignUserToRoleView.as_view(), name='admin-role-assign-user'),

    # Управление правами роли
    path('roles/<int:pk>/permissions/', RolePermissionsView.as_view(), name='admin-role-permissions'),

    # Управление правами и ресурсами
    path('permissions/', PermissionListCreateView.as_view(), name='admin-permissions'),
    path('resources/', ResourceListView.as_view(), name='admin-resources'),

    # Пользователи
    path('users/', UserListView.as_view(), name='admin-users'),
]
