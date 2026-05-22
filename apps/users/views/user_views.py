"""
Управление профилем текущего пользователя.

Один эндпоинт /api/users/me/ поддерживает три HTTP-метода:
  GET    — посмотреть свой профиль
  PATCH  — обновить своё ФИО
  DELETE — удалить свой аккаунт (мягко: is_active=False)
"""

from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.users.models import RefreshToken
from apps.users.serializers import UserProfileSerializer, UserUpdateSerializer


class MeView(APIView):
    """
    Управление профилем авторизованного пользователя.
    Все методы требуют валидного JWT токена.
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """
        Возвращает профиль текущего пользователя.
        """
        serializer = UserProfileSerializer(request.user)
        return Response(serializer.data)

    def patch(self, request):
        """
        Частичное обновление профиля (только ФИО).
        """
        serializer = UserUpdateSerializer(request.user, data=request.data, partial=True)

        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        user = serializer.save()
        # Возвращаем полный профиль, а не обновлённые поля
        return Response(UserProfileSerializer(user).data)

    def delete(self, request):
        """
        Мягкое удаление аккаунта.
        """
        user = request.user

        # Деактивируем аккаунт
        user.is_active = False
        user.save()

        # Отзываем все активные refresh токены этого пользователя.
        RefreshToken.objects.filter(user=user, revoked=False).update(revoked=True)

        return Response(
            {'detail': 'Аккаунт деактивирован. Вы вышли из системы.'},
            status=status.HTTP_200_OK,
        )
