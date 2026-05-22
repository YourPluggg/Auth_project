import os
from pathlib import Path
from decouple import config

# Корень проекта
BASE_DIR = Path(__file__).resolve().parent.parent

# Ключ для подписи JWT и сессий.
SECRET_KEY = config('SECRET_KEY', default='django-insecure-dev-key-change-in-production')

# # В проде будет - False иначе видны будут детали ошибок
DEBUG = config('DEBUG', default=True, cast=bool)

ALLOWED_HOSTS = ['*']

INSTALLED_APPS = [
    #Стандартные
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',

    # Сторонние
    'rest_framework',
    'corsheaders',

    # Наши приложения
    'apps.users',           # Пользователи и JWT
    'apps.access_control',  # Роли и права (RBAC)
    'apps.business',        # Mock бизнес-объекты
]

# Каждый запрос проходит через этот список сверху вниз, ответ — снизу вверх
MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'config.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'config.wsgi.application'

# Подключение к PostgreSQL, параметры из .env
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': config('DB_NAME', default='auth_db'),
        'USER': config('DB_USER', default='postgres'),
        'PASSWORD': config('DB_PASSWORD', default='postgres'),
        'HOST': config('DB_HOST', default='localhost'),
        'PORT': config('DB_PORT', default='5432'),
    }
}

# Наша модель пользователя вместо стандартной (нужен вход по email)
# Менять после первой миграции нельзя!
AUTH_USER_MODEL = 'users.CustomUser'

REST_FRAMEWORK = {
    # Наш JWT-класс определяет пользователя по токену
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'apps.users.authentication.JWTAuthentication',
    ],
    # Все эндпоинты закрыты по умолчанию — открытые помечаем AllowAny
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticated',
    ],
    # DRF по умолчанию отдаёт 403 вместо 401 при проблемах с токеном
    'EXCEPTION_HANDLER': 'apps.users.exceptions.custom_exception_handler',
}

CORS_ALLOW_ALL_ORIGINS = True  # Только для разработки

AUTH_PASSWORD_VALIDATORS = []  # Валидацию сложности пароля отключена

LANGUAGE_CODE = 'ru-ru'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True

STATIC_URL = 'static/'
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# Время жизни токенов. Access — 15 мин, Refresh — 7 дней
JWT_ACCESS_TOKEN_LIFETIME_MINUTES = config('JWT_ACCESS_TOKEN_LIFETIME_MINUTES', default=15, cast=int)
JWT_REFRESH_TOKEN_LIFETIME_DAYS = config('JWT_REFRESH_TOKEN_LIFETIME_DAYS', default=7, cast=int)