"""
Три элемента:
  1. user_has_permission()  — функция-проверка, делает SQL-запрос по цепочке связей
  2. require_permission()   — фабрика DRF permission-классов для декларативного использования
  3. IsAdmin                — специальный класс для защиты admin-эндпоинтов
"""

from rest_framework.permissions import BasePermission
from rest_framework.exceptions import PermissionDenied

from apps.access_control.models import UserRole, RolePermission, Permission, Resource


def user_has_permission(user, resource_name: str, action: str) -> bool:
    """
    Проверяет, имеет ли пользователь право на действие с ресурсом.
    Фильтрует одновременно по:
      - resource__name = resource_name (например 'products')
      - action = action (например 'read')
      - конечный пользователь = user
    Если хоть одна такая запись найдена — у пользователя есть это право
    """
    if not user or not user.is_authenticated or not user.is_active:
        return False

    # Суперпользователь и is_staff обходят все проверки прав.
    if user.is_staff:
        return True

    return Permission.objects.filter(
        resource__name=resource_name,
        action=action,
        role_permissions__role__user_roles__user=user,
    ).exists()


def require_permission(resource_name: str, action: str):
    """
    Фабрика permission-классов.
    """
    class ResourcePermission(BasePermission):
        def has_permission(self, request, view):
            # Если пользователь не аутентифицирован — пропускаем
            if not request.user or not request.user.is_authenticated:
                return False

            if not user_has_permission(request.user, resource_name, action):
                raise PermissionDenied(
                    f"У вас нет права '{action}' на ресурс '{resource_name}'."
                )
            return True

    # Даём классу имя для отладки
    ResourcePermission.__name__ = f"Can{action.capitalize()}{resource_name.capitalize()}"
    return ResourcePermission


class IsAdmin(BasePermission):
    """
    Permission-класс: разрешает доступ только администраторам.
    """

    message = 'Доступ разрешён только администраторам.'

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False

        # Технический суперпользователь Django
        if request.user.is_staff:
            return True

        # Пользователь с ролью 'admin'
        return UserRole.objects.filter(
            user=request.user,
            role__name='admin'
        ).exists()
