"""
Чтобы Django нашёл команду, файл должен лежать строго в:
  <app>/management/commands/<имя_команды>.py

Что делает команда:
  1. Создаёт ресурсы (products, orders, users, roles, permissions)
  2. Создаёт все возможные права (5 ресурсов × 4 действия = 20 Permission)
  3. Создаёт роли и назначает им права согласно матрице ROLE_PERMISSIONS
  4. Создаёт тестовых пользователей и назначает им роли

Безопасность повторного запуска:
  Везде используется get_or_create() — если запись уже есть, она не дублируется.
  Можно запускать команду сколько угодно раз без ошибок.
"""

from django.core.management.base import BaseCommand
from django.db import transaction

from apps.access_control.models import Role, Resource, Permission, UserRole, RolePermission
from apps.users.models import CustomUser


# ── Конфигурация тестовых данных ──────────────────────────────────────────────

# Ресурсы которые существуют в системе
RESOURCES = [
    ('products',    'Товары/продукты'),
    ('orders',      'Заказы'),
    ('users',       'Пользователи системы'),
    ('roles',       'Роли и права доступа'),
    ('permissions', 'Права доступа'),
]

# Все возможные действия
ACTIONS = ['read', 'create', 'update', 'delete']

# Матрица прав:
# Определяет что каждая роль МОЖЕТ делать
ROLE_PERMISSIONS = {
    'admin': {
        'products':    ['read', 'create', 'update', 'delete'],
        'orders':      ['read', 'create', 'update', 'delete'],
        'users':       ['read', 'create', 'update', 'delete'],
        'roles':       ['read', 'create', 'update', 'delete'],
        'permissions': ['read', 'create', 'update', 'delete'],
    },
    'manager': {
        'products': ['read', 'create', 'update'],
        'orders':   ['read', 'create', 'update'],
        'users':    ['read'],
    },
    'viewer': {
        'products': ['read'],
        'orders':   ['read'],
    },
}

# Тестовые пользователи
TEST_USERS = [
    {
        'email': 'admin@example.com',
        'password': 'Admin1234!',
        'first_name': 'Алексей',
        'last_name': 'Администратов',
        'patronymic': 'Иванович',
        'is_staff': True,   # Суперпользователь
        'role': 'admin',
    },
    {
        'email': 'manager@example.com',
        'password': 'Manager1234!',
        'first_name': 'Мария',
        'last_name': 'Менеджерова',
        'patronymic': 'Петровна',
        'role': 'manager',
    },
    {
        'email': 'viewer@example.com',
        'password': 'Viewer1234!',
        'first_name': 'Виктор',
        'last_name': 'Просмотров',
        'patronymic': 'Сергеевич',
        'role': 'viewer',
    },
    {
        'email': 'user@example.com',
        'password': 'User1234!',
        'first_name': 'Иван',
        'last_name': 'Обычный',
        'patronymic': '',
        'role': None,   # Без роли — все запросы дадут 403
    },
]


class Command(BaseCommand):
    help = 'Seed database with roles, permissions, resources and test users'

    @transaction.atomic
    def handle(self, *args, **options):
        # Ресурсы
        self.stdout.write(self.style.MIGRATE_HEADING('=== Seed: Resources ==='))
        resources = {}
        for name, description in RESOURCES:
            # найти запись с name=name, или создать с defaults=...
            # Возвращает — создан ли новый объект
            r, created = Resource.objects.get_or_create(name=name, defaults={'description': description})
            resources[name] = r  # Кешируем в словарь
            self.stdout.write(f'  {"Created" if created else "Exists"}: Resource({name})')

        # Права доступа (все комбинации)
        self.stdout.write(self.style.MIGRATE_HEADING('=== Seed: Permissions ==='))
        permissions = {}
        for res_name, resource in resources.items():
            permissions[res_name] = {}
            for action in ACTIONS:
                p, created = Permission.objects.get_or_create(resource=resource, action=action)
                permissions[res_name][action] = p  # Кешируем для шага 3
                self.stdout.write(f'  {"Created" if created else "Exists"}: Permission({res_name}:{action})')

        # Роли и назначение прав
        self.stdout.write(self.style.MIGRATE_HEADING('=== Seed: Roles ==='))
        roles = {}
        for role_name, resource_actions in ROLE_PERMISSIONS.items():
            role, created = Role.objects.get_or_create(
                name=role_name,
                defaults={'description': f'Роль: {role_name}'}
            )
            roles[role_name] = role  # Кешируем
            self.stdout.write(f'  {"Created" if created else "Exists"}: Role({role_name})')

            # Назначаем права роли согласно матрице
            for res_name, actions in resource_actions.items():
                for action in actions:
                    perm = permissions[res_name][action]
                    rp, rp_created = RolePermission.objects.get_or_create(role=role, permission=perm)
                    if rp_created:
                        self.stdout.write(f'    → {role_name}: {res_name}:{action}')

        # Тестовые пользователи
        self.stdout.write(self.style.MIGRATE_HEADING('=== Seed: Users ==='))
        for user_data in TEST_USERS:
            role_name = user_data.pop('role')
            is_staff = user_data.pop('is_staff', False)
            password = user_data.pop('password')

            # по email — главный уникальный идентификатор
            user, created = CustomUser.objects.get_or_create(
                email=user_data['email'],
                defaults={**user_data, 'is_staff': is_staff},
            )
            if created:
                # Пароль нужно хешировать отдельно
                user.set_password(password)
                user.save()
                self.stdout.write(f'  Created: User({user.email})')
            else:
                self.stdout.write(f'  Exists:  User({user.email})')

            # Назначаем роль если указана
            if role_name:
                role = roles[role_name]
                ur, ur_created = UserRole.objects.get_or_create(user=user, role=role)
                if ur_created:
                    self.stdout.write(f'    → Assigned role: {role_name}')

        # Итог
        self.stdout.write(self.style.SUCCESS('\n✓ Seed complete!\n'))
        self.stdout.write(self.style.WARNING(
            'Test accounts:\n'
            '  admin@example.com    / Admin1234!    (role: admin, is_staff=True)\n'
            '  manager@example.com  / Manager1234!  (role: manager)\n'
            '  viewer@example.com   / Viewer1234!   (role: viewer)\n'
            '  user@example.com     / User1234!     (no role — 403 on all resources)\n'
        ))
