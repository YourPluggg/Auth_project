"""
Описывают как преобразовать модели
в JSON для ответов API и как валидировать входящие данные при изменениях.
"""

from rest_framework import serializers
from apps.access_control.models import Role, Permission, Resource, UserRole, RolePermission


class ResourceSerializer(serializers.ModelSerializer):
    """Сериализатор ресурса. Используется для списка и создания ресурсов."""
    class Meta:
        model = Resource
        fields = ('id', 'name', 'description')


class PermissionSerializer(serializers.ModelSerializer):
    """
    Сериализатор права доступа.
    """
    resource_name = serializers.CharField(source='resource.name', read_only=True)

    class Meta:
        model = Permission
        fields = ('id', 'resource', 'resource_name', 'action')


class RolePermissionSerializer(serializers.ModelSerializer):
    """
    Сериализатор связи роль-право.
    """
    permission_str = serializers.StringRelatedField(source='permission', read_only=True)

    class Meta:
        model = RolePermission
        fields = ('id', 'permission', 'permission_str')


class RoleSerializer(serializers.ModelSerializer):
    """
    Полный сериализатор роли — для чтения.
    """
    permissions = serializers.SerializerMethodField()

    class Meta:
        model = Role
        fields = ('id', 'name', 'description', 'permissions')

    def get_permissions(self, obj):
        """
        Собираем список строк вида 'resource:action' для всех прав роли.
        """
        return [
            str(rp.permission)
            for rp in obj.role_permissions.select_related('permission__resource')
        ]


class RoleCreateUpdateSerializer(serializers.ModelSerializer):
    """
    Сериализатор для создания/изменения роли.
    """
    class Meta:
        model = Role
        fields = ('id', 'name', 'description')


class AssignRoleSerializer(serializers.Serializer):
    """
    Валидатор для назначения/снятия роли у пользователя.
    """
    user_id = serializers.UUIDField()  # Автоматически валидирует

    def validate_user_id(self, value):
        """
        Здесь проверяем что пользователь реально существует.
        """
        from apps.users.models import CustomUser
        try:
            CustomUser.objects.get(id=value, is_active=True)
        except CustomUser.DoesNotExist:
            raise serializers.ValidationError('Пользователь не найден.')
        return value


class AddPermissionToRoleSerializer(serializers.Serializer):
    """
    Валидатор для добавления/удаления права у роли.
    """
    permission_id = serializers.IntegerField()

    def validate_permission_id(self, value):
        if not Permission.objects.filter(id=value).exists():
            raise serializers.ValidationError('Право доступа не найдено.')
        return value


class CreatePermissionSerializer(serializers.ModelSerializer):
    """
    Сериализатор для создания нового права доступа.
    """
    # Принимаем на входе, но не включаем в ответ
    resource_name = serializers.CharField(write_only=True)

    class Meta:
        model = Permission
        fields = ('id', 'resource_name', 'action')

    def validate_resource_name(self, value):
        """Проверяем что такой ресурс существует в системе."""
        if not Resource.objects.filter(name=value).exists():
            raise serializers.ValidationError(f"Ресурс '{value}' не найден.")
        return value

    def create(self, validated_data):
        """
        Заменяем resource_name на реальный объект Resource при создании.
        """
        resource_name = validated_data.pop('resource_name')
        resource = Resource.objects.get(name=resource_name)
        return Permission.objects.create(resource=resource, **validated_data)
