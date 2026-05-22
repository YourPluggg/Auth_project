# Auth System — Django REST Framework + PostgreSQL

## Описание

Backend-приложение с собственной системой аутентификации и авторизации на основе JWT-токенов и гибкой RBAC (Role-Based Access Control) модели.

---

## Структура управления доступом (RBAC)

### Концепция

Система использует **трёхуровневую модель**: Пользователь → Роли → Права доступа к ресурсам.

```
User ──< UserRole >── Role ──< RolePermission >── Permission ──> Resource + Action
```

### Таблицы БД

#### `users` (CustomUser)
| Поле | Тип | Описание |
|------|-----|----------|
| id | UUID | Первичный ключ |
| email | VARCHAR(255) | Уникальный, используется для входа |
| first_name | VARCHAR(100) | Имя |
| last_name | VARCHAR(100) | Фамилия |
| patronymic | VARCHAR(100) | Отчество |
| password_hash | VARCHAR | Хеш пароля (bcrypt) |
| is_active | BOOLEAN | False = мягкое удаление |
| is_staff | BOOLEAN | Доступ к Django admin |
| created_at | TIMESTAMP | Дата регистрации |
| updated_at | TIMESTAMP | Дата последнего обновления |

#### `roles`
| Поле | Тип | Описание |
|------|-----|----------|
| id | INT | Первичный ключ |
| name | VARCHAR(100) | Уникальное имя роли (admin, manager, viewer и др.) |
| description | TEXT | Описание роли |

#### `user_roles` (M2M)
| Поле | Тип | Описание |
|------|-----|----------|
| user_id | FK → users | Пользователь |
| role_id | FK → roles | Роль |
| assigned_at | TIMESTAMP | Когда назначена |

#### `resources`
| Поле | Тип | Описание |
|------|-----|----------|
| id | INT | Первичный ключ |
| name | VARCHAR(100) | Системное имя ресурса (products, orders, users и др.) |
| description | TEXT | Описание ресурса |

#### `permissions`
| Поле | Тип | Описание |
|------|-----|----------|
| id | INT | Первичный ключ |
| resource_id | FK → resources | К какому ресурсу |
| action | VARCHAR(50) | Действие: read / create / update / delete |

#### `role_permissions` (M2M)
| Поле | Тип | Описание |
|------|-----|----------|
| role_id | FK → roles | Роль |
| permission_id | FK → permissions | Право доступа |

#### `refresh_tokens`
| Поле | Тип | Описание |
|------|-----|----------|
| id | UUID | Первичный ключ |
| user_id | FK → users | Владелец токена |
| token_hash | VARCHAR | Хеш refresh-токена |
| expires_at | TIMESTAMP | Когда истекает |
| revoked | BOOLEAN | Отозван ли токен |
| created_at | TIMESTAMP | Когда создан |

---

## Логика авторизации

1. При логине выдаётся **JWT access token** (живёт 15 минут) и **refresh token** (живёт 7 дней, хранится в БД).
2. При каждом запросе middleware проверяет `Authorization: Bearer <token>`.
3. Если токен не найден или невалиден → **401 Unauthorized**.
4. Если пользователь найден → проверяем, есть ли у него через цепочку `User → UserRole → Role → RolePermission → Permission(resource, action)` соответствующее право.
5. Если права нет → **403 Forbidden**.
6. Если право есть → запрос обрабатывается.

---

## Предустановленные роли и права (seed-данные)

| Роль | Ресурс | Действия |
|------|--------|----------|
| admin | users | read, create, update, delete |
| admin | products | read, create, update, delete |
| admin | orders | read, create, update, delete |
| admin | roles | read, create, update, delete |
| admin | permissions | read, create, update, delete |
| manager | products | read, create, update |
| manager | orders | read, create, update |
| viewer | products | read |
| viewer | orders | read |

---

## Установка и запуск

```bash
# 1. Клонировать проект и перейти в директорию
cd auth_project

# 2. Создать виртуальное окружение
python -m venv venv
source venv/bin/activate  # Linux/Mac
# или: venv\Scripts\activate  # Windows

# 3. Установить зависимости
pip install -r requirements.txt

# 4. Настроить .env (скопировать из .env.example)
cp .env.example .env
# Заполнить DB_NAME, DB_USER, DB_PASSWORD, SECRET_KEY

# 5. Применить миграции
python manage.py migrate

# 6. Загрузить тестовые данные
python manage.py seed_data

# 7. Запустить сервер
python manage.py runserver
```

---

## API Endpoints

### Аутентификация
| Метод | URL | Описание |
|-------|-----|----------|
| POST | `/api/auth/register/` | Регистрация |
| POST | `/api/auth/login/` | Вход |
| POST | `/api/auth/logout/` | Выход |
| POST | `/api/auth/refresh/` | Обновление access токена |

### Пользователь
| Метод | URL | Описание |
|-------|-----|----------|
| GET | `/api/users/me/` | Профиль текущего пользователя |
| PATCH | `/api/users/me/` | Обновление профиля |
| DELETE | `/api/users/me/` | Мягкое удаление аккаунта |

### Управление ролями/правами (только admin)
| Метод | URL | Описание |
|-------|-----|----------|
| GET | `/api/admin/roles/` | Список ролей |
| POST | `/api/admin/roles/` | Создать роль |
| GET/PUT/DELETE | `/api/admin/roles/<id>/` | Роль по ID |
| GET | `/api/admin/permissions/` | Список прав |
| POST | `/api/admin/permissions/` | Создать право |
| POST | `/api/admin/roles/<id>/assign-user/` | Назначить роль пользователю |

### Бизнес-ресурсы (Mock)
| Метод | URL | Право |
|-------|-----|-------|
| GET | `/api/products/` | products:read |
| POST | `/api/products/` | products:create |
| PUT | `/api/products/<id>/` | products:update |
| DELETE | `/api/products/<id>/` | products:delete |
| GET | `/api/orders/` | orders:read |
| POST | `/api/orders/` | orders:create |
