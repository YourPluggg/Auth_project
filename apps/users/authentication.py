"""
Собственный механизм JWT-аутентификации.

Здесь реализовано три вещи:
  1. generate_tokens()    — создание пары access + refresh токенов при логине
  2. decode_access_token() — проверка и декодирование access токена при каждом запросе
  3. JWTAuthentication    — класс, который вызывает автоматически
                            при каждом входящем запросе

  Проверить токен можно без обращения к БД — просто пересчитав подпись.
  Это делает JWT быстрым (нет лишних запросов к БД при каждом API-вызове).
"""

import jwt
import hashlib
from datetime import datetime, timezone
from django.conf import settings
from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed


def generate_tokens(user_id: str) -> dict:
    """
    Создаёт пару токенов для пользователя после успешного входа.
    """
    import secrets
    from datetime import timedelta

    now = datetime.now(tz=timezone.utc)

    # Access token (JWT)
    access_payload = {
        'user_id': str(user_id),  # JWT работает с JSON, поэтому строка
        'type': 'access',         # Явно помечаем тип
        'iat': now,               # Когда выдан
        'exp': now + timedelta(minutes=settings.JWT_ACCESS_TOKEN_LIFETIME_MINUTES),  # истечение
    }
    access_token = jwt.encode(access_payload, settings.SECRET_KEY, algorithm='HS256')

    # Refresh token
    # Генерирует криптографически стойкую случайную строку.
    refresh_raw = secrets.token_urlsafe(64)
    refresh_expires = now + timedelta(days=settings.JWT_REFRESH_TOKEN_LIFETIME_DAYS)

    return {
        'access_token': access_token,
        'refresh_token': refresh_raw,
        'refresh_expires_at': refresh_expires,
        # Хеш для хранения в БД
        'refresh_token_hash': hashlib.sha256(refresh_raw.encode()).hexdigest(),
    }


def decode_access_token(token: str) -> dict:
    """
    Декодирует и валидирует access JWT токен.
    """
    try:
        # Одновременно проверяем подпись и время истечения
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=['HS256'])

        # Дополнительная проверка типа токена.
        if payload.get('type') != 'access':
            raise AuthenticationFailed('Неверный тип токена.')

        return payload

    except jwt.ExpiredSignatureError:
        # Токен валиден по подписи, но время exp уже прошло
        raise AuthenticationFailed('Токен истёк.')
    except jwt.InvalidTokenError:
        # Подпись не совпала, токен повреждён, неверный формат и т.д.
        raise AuthenticationFailed('Невалидный токен.')


class JWTAuthentication(BaseAuthentication):
    """
    Класс аутентификации.
    """

    def authenticate(self, request):
        """
        Основной метод. Возвращает кортеж (user, token) или None.
        """
        auth_header = request.headers.get('Authorization', '')

        # Ожидаем заголовок "
        if not auth_header.startswith('Bearer '):
            # Заголовка нет или другой тип
            return None

        # Извлекаем сам токен
        token = auth_header.split(' ', 1)[1].strip()

        # Декодируем и валидируем
        payload = decode_access_token(token)

        # Загружаем пользователя из БД по ID из payload.
        # Деактивированные пользователи не могут войти.
        from apps.users.models import CustomUser
        try:
            user = CustomUser.objects.get(id=payload['user_id'], is_active=True)
        except CustomUser.DoesNotExist:
            raise AuthenticationFailed('Пользователь не найден или деактивирован.')

        return (user, token)

    def authenticate_header(self, request):
        """
        Возвращает строку для заголовка.
        """
        return 'Bearer'
