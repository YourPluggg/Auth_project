"""
View-обработчики для аутентификации.

Четыре эндпоинта:
  POST /api/auth/register/ — создать аккаунт
  POST /api/auth/login/    — войти, получить токены
  POST /api/auth/logout/   — выйти, отозвать refresh token
  POST /api/auth/refresh/  — обменять refresh token на новый access token
"""

import hashlib
from datetime import datetime, timezone

from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.users.authentication import generate_tokens
from apps.users.models import CustomUser, RefreshToken
from apps.users.serializers import LoginSerializer, RegisterSerializer, UserProfileSerializer


class RegisterView(APIView):
    """
    Регистрация нового пользователя.
    """
    permission_classes = [AllowAny]

    def post(self, request):
        # Передаём тело запроса в сериализатор для валидации
        serializer = RegisterSerializer(data=request.data)

        # Запускает все валидаторы. При ошибке — False.
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        user = serializer.save()

        return Response(
            {
                'detail': 'Регистрация прошла успешно.',
                'user': UserProfileSerializer(user).data,  # Профиль без пароля
            },
            status=status.HTTP_201_CREATED,  # Успех
        )


class LoginView(APIView):
    """
    Вход в систему — выдача JWT токенов.
    """
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        email = serializer.validated_data['email']
        password = serializer.validated_data['password']

        # Ищем пользователя по email.
        try:
            user = CustomUser.objects.get(email=email)
        except CustomUser.DoesNotExist:
            # Возвращаем одно и то же сообщение для несуществующего email И неверного пароля.
            return Response(
                {'detail': 'Неверный email или пароль.'},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        # Проверяем что аккаунт не деактивирован (мягкое удаление)
        if not user.is_active:
            return Response(
                {'detail': 'Аккаунт деактивирован.'},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        # Ххеширует введённый пароль и сравнивает с хешем из БД.
        if not user.check_password(password):
            return Response(
                {'detail': 'Неверный email или пароль.'},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        # Генерируем пару токенов
        tokens = generate_tokens(user.id)

        # Сохраняем ХЕШ refresh токена в БД.
        RefreshToken.objects.create(
            user=user,
            token_hash=tokens['refresh_token_hash'],
            expires_at=tokens['refresh_expires_at'],
        )

        return Response(
            {
                'access_token': tokens['access_token'],
                'refresh_token': tokens['refresh_token'],
                'user': UserProfileSerializer(user).data,
            },
            status=status.HTTP_200_OK,
        )


class LogoutView(APIView):
    """
    Выход из системы — отзыв refresh токена.
    """
    permission_classes = [IsAuthenticated]

    def post(self, request):
        refresh_token_raw = request.data.get('refresh_token')

        if refresh_token_raw:
            # Хешируем переданный токен и ищем в БД
            token_hash = hashlib.sha256(refresh_token_raw.encode()).hexdigest()
            # Отзываем токен
            RevCount = RefreshToken.objects.filter(
                user=request.user,    # Нельзя отозвать чужой токен
                token_hash=token_hash,
                revoked=False         # Уже отозванные не трогаем
            ).update(revoked=True)

        return Response({'detail': 'Вы успешно вышли из системы.'}, status=status.HTTP_200_OK)


class RefreshTokenView(APIView):
    """
    Обновление access token с помощью refresh token.
    """
    permission_classes = [AllowAny]  # Access token уже истёк

    def post(self, request):
        refresh_token_raw = request.data.get('refresh_token')
        if not refresh_token_raw:
            return Response({'detail': 'refresh_token обязателен.'}, status=status.HTTP_400_BAD_REQUEST)

        # Хешируем и ищем в БД
        token_hash = hashlib.sha256(refresh_token_raw.encode()).hexdigest()
        now = datetime.now(tz=timezone.utc)

        try:
            # Ищем токен, одновременно проверяя, не отозван ли он или не истёк по времени.
            db_token = RefreshToken.objects.select_related('user').get(
                token_hash=token_hash,
                revoked=False,
                expires_at__gt=now,
            )
        except RefreshToken.DoesNotExist:
            return Response(
                {'detail': 'Refresh-токен недействителен или истёк.'},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        user = db_token.user

        # Дополнительная проверка: пользователь мог быть деактивирован пока токен действителен
        if not user.is_active:
            return Response({'detail': 'Аккаунт деактивирован.'}, status=status.HTTP_401_UNAUTHORIZED)

        db_token.revoked = True
        db_token.save()

        # Генерируем и сохраняем новую пару токенов
        tokens = generate_tokens(user.id)
        RefreshToken.objects.create(
            user=user,
            token_hash=tokens['refresh_token_hash'],
            expires_at=tokens['refresh_expires_at'],
        )

        return Response(
            {
                'access_token': tokens['access_token'],
                'refresh_token': tokens['refresh_token'],  # Новый refresh токен
            },
            status=status.HTTP_200_OK,
        )
