"""
RBAC = Управление доступом на основе ролей.

Концепция:
  Вместо того чтобы назначать права каждому пользователю напрямую,
  мы создаём роли (наборы прав) и назначаем роли пользователям.
  чтобы изменить права всех менеджеров — меняем одну роль,
  а не сотни записей пользователей.

Таблицы в БД:
  roles            — справочник ролей
  user_roles       — кто какую роль имеет
  resources        — справочник ресурсов
  permissions      — пара ресурс/действие
  role_permissions — какие права есть у роли
"""

from django.db import models
from django.conf import settings


class Role(models.Model):
    name = models.CharField(max_length=100, unique=True)  # Уникальное системное имя
    description = models.TextField(blank=True, default='')

    class Meta:
        db_table = 'roles'
        verbose_name = 'Роль'
        verbose_name_plural = 'Роли'

    def __str__(self):
        return self.name


class UserRole(models.Model):
    """
    Связь пользователя с ролью (промежуточная таблица).
    """
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,  # Ссылаемся через настройку
        on_delete=models.CASCADE,  # Удалить пользователя
        related_name='user_roles'
    )
    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name='user_roles')
    assigned_at = models.DateTimeField(auto_now_add=True)  # Когда роль была назначена

    class Meta:
        db_table = 'user_roles'
        unique_together = ('user', 'role')  # Один пользователь — одна роль
        verbose_name = 'Роль пользователя'

    def __str__(self):
        return f"{self.user.email} → {self.role.name}"


class Resource(models.Model):
    """
    Ресурс — объект системы, доступ к которому мы контролируем.
    """
    name = models.CharField(max_length=100, unique=True)  # Системное имя
    description = models.TextField(blank=True, default='')

    class Meta:
        db_table = 'resources'
        verbose_name = 'Ресурс'
        verbose_name_plural = 'Ресурсы'

    def __str__(self):
        return self.name


class Action(models.TextChoices):
    """
    Перечисление допустимых действий над ресурсом.
    """
    READ   = 'read',   'Чтение'
    CREATE = 'create', 'Создание'
    UPDATE = 'update', 'Обновление'
    DELETE = 'delete', 'Удаление'


class Permission(models.Model):
    """
    Право доступа — конкретное действие над конкретным ресурсом.
    """
    resource = models.ForeignKey(Resource, on_delete=models.CASCADE, related_name='permissions')
    action = models.CharField(max_length=50, choices=Action.choices)

    class Meta:
        db_table = 'permissions'
        unique_together = ('resource', 'action')
        verbose_name = 'Право доступа'
        verbose_name_plural = 'Права доступа'

    def __str__(self):
        # Строковое представление: "products:read"
        return f"{self.resource.name}:{self.action}"


class RolePermission(models.Model):
    """
    Связь роли с правом доступа (промежуточная таблица).
    """
    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name='role_permissions')
    permission = models.ForeignKey(Permission, on_delete=models.CASCADE, related_name='role_permissions')

    class Meta:
        db_table = 'role_permissions'
        unique_together = ('role', 'permission')
        verbose_name = 'Право роли'

    def __str__(self):
        return f"{self.role.name} → {self.permission}"
