"""
Модели пользователя и refresh-токенов.
"""

import uuid
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models


class CustomUserManager(BaseUserManager):
    """
    Менеджер — это класс, который управляет созданием объектов модели.
    """

    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('Email обязателен')
        # Приводим домен к нижнему регистру
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        # хеширует пароль.
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        # Суперпользователь
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        return self.create_user(email, password, **extra_fields)


class CustomUser(AbstractBaseUser, PermissionsMixin):
    """
    Модель пользователя — таблица 'users' в БД.
    """

    # безопаснее автокриментного ID
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    # Email — уникальный идентификатор пользователя
    email = models.EmailField(unique=True)

    # ФИО
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    patronymic = models.CharField(max_length=100, blank=True, default='')  # Необязательное

    # "Мягкое удаление".
    is_active = models.BooleanField(default=True)

    # Доступ к Django admin (/admin/).
    is_staff = models.BooleanField(default=False)

    # Временные метки — ставится один раз при создании,
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = CustomUserManager()

    # Для входа используем email вместо username
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['first_name', 'last_name']

    class Meta:
        db_table = 'users'
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'

    def __str__(self):
        return self.email

    @property
    def full_name(self):
        """
        Возвращает полное ФИО.
        """
        parts = [self.last_name, self.first_name, self.patronymic]
        return ' '.join(p for p in parts if p)


class RefreshToken(models.Model):
    """
    Модель refresh-токена — таблица 'refresh_tokens' в БД.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    # Связь с пользователем: при удалении пользователя — все его токены тоже удаляются
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='refresh_tokens')

    # Хеш токена.
    token_hash = models.CharField(max_length=255)

    # Когда токен перестаёт быть действительным по времени
    expires_at = models.DateTimeField()

    # Флаг отзыва (если True - токен недействителен)
    revoked = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'refresh_tokens'
        verbose_name = 'Refresh-токен'

    def __str__(self):
        return f"Token for {self.user.email}"
