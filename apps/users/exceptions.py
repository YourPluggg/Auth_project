"""
Кастомный обработчик ошибок .
"""

from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status
from rest_framework.exceptions import AuthenticationFailed, NotAuthenticated


def custom_exception_handler(exc, context):
    """
    Вызывается при любом необработанном исключении во view.
    """

    # Вызываем стандартный обработчик
    response = exception_handler(exc, context)

    # Перехватываем ошибки аутентификации и меняем статус код на правильный 401
    if isinstance(exc, (AuthenticationFailed, NotAuthenticated)):
        return Response(
            # Может быть строка, список или словарь
            {'detail': str(exc.detail) if hasattr(exc, 'detail') else str(exc)},
            status=status.HTTP_401_UNAUTHORIZED
        )

    # Для всех остальных ошибок возвращаем стандартный обработчик
    return response
