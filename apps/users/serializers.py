"""
Сериализаторы для работы с пользователями.
"""

from rest_framework import serializers
from apps.users.models import CustomUser


class RegisterSerializer(serializers.ModelSerializer):
    """
    Валидатор и создатель пользователя при регистрации.
    """

    # Поле принимается на входе, но не включается в ответ.
    password = serializers.CharField(write_only=True, min_length=8)
    password_confirm = serializers.CharField(write_only=True)

    class Meta:
        model = CustomUser
        fields = ('email', 'first_name', 'last_name', 'patronymic', 'password', 'password_confirm')

    def validate(self, data):
        """
        validate() вызывается после валидации каждого поля по отдельности.
        """
        if data['password'] != data['password_confirm']:
            raise serializers.ValidationError({'password_confirm': 'Пароли не совпадают.'})
        return data

    def create(self, validated_data):
        """
        Создаёт пользователя после успешной валидации.
        """
        validated_data.pop('password_confirm')
        password = validated_data.pop('password')
        user = CustomUser(**validated_data)
        user.set_password(password)
        user.save()
        return user


class LoginSerializer(serializers.Serializer):
    """
    Простая валидация данных для входа.
    """
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)


class UserProfileSerializer(serializers.ModelSerializer):
    """
    Сериализатор для отображения профиля пользователя.
    """

    # Поле только для чтения — нельзя изменить через API.
    full_name = serializers.ReadOnlyField()

    # Вычисляемое поле, значение берётся из get_roles
    roles = serializers.SerializerMethodField()

    class Meta:
        model = CustomUser
        fields = ('id', 'email', 'first_name', 'last_name', 'patronymic',
                  'full_name', 'is_active', 'created_at', 'updated_at', 'roles')
        read_only_fields = ('id', 'email', 'is_active', 'created_at', 'updated_at')

    def get_roles(self, obj):
        """
        Возвращает список имён ролей пользователя.
        """
        return list(obj.user_roles.select_related('role').values_list('role__name', flat=True))


class UserUpdateSerializer(serializers.ModelSerializer):
    """
    Сериализатор для обновления профиля (PATCH /api/users/me/).
    """

    class Meta:
        model = CustomUser
        # Только эти поля можно обновить через профиль
        fields = ('first_name', 'last_name', 'patronymic')

    def update(self, instance, validated_data):
        """
        Обновляет переданные поля пользователя.
        """
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()  # В БД update только изменённых полей
        return instance
