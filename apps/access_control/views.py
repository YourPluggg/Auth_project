"""
Все эндпоинты в этом файле доступны администраторам (только им)

Возможности:
  — Просмотр, создание, изменение, удаление ролей
  — Назначение/снятие роли у пользователя
  — Добавление/удаление прав у роли
  — Просмотр и создание прав доступа и ресурсов
  — Список всех пользователей с их ролями
"""

from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.access_control.models import Role, Permission, Resource, UserRole, RolePermission
from apps.access_control.permissions import IsAdmin
from apps.access_control.serializers import (
    RoleSerializer, RoleCreateUpdateSerializer,
    PermissionSerializer, ResourceSerializer,
    AssignRoleSerializer, AddPermissionToRoleSerializer,
    CreatePermissionSerializer,
)
from apps.users.models import CustomUser
from apps.users.serializers import UserProfileSerializer


# Роли: список и создание

class RoleListCreateView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    def get(self, request):
        # Эффективная загрузка связанных объектов
        # В ином случаи при сериализации каждой роли был бы отдельный запрос к БД.
        roles = Role.objects.prefetch_related('role_permissions__permission__resource')
        return Response(RoleSerializer(roles, many=True).data)

    def post(self, request):
        serializer = RoleCreateUpdateSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        role = serializer.save()
        return Response(RoleSerializer(role).data, status=status.HTTP_201_CREATED)


# Роль: просмотр, изменение, удаление

class RoleDetailView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    def _get_role(self, pk):
        """
        Вспомогательный метод — получить роль или None.
        """
        try:
            return Role.objects.prefetch_related('role_permissions__permission__resource').get(pk=pk)
        except Role.DoesNotExist:
            return None

    def get(self, request, pk):
        role = self._get_role(pk)
        if not role:
            return Response({'detail': 'Роль не найдена.'}, status=status.HTTP_404_NOT_FOUND)
        return Response(RoleSerializer(role).data)

    def put(self, request, pk):
        role = self._get_role(pk)
        if not role:
            return Response({'detail': 'Роль не найдена.'}, status=status.HTTP_404_NOT_FOUND)
        # обновляем существующий объект, не создаём новый
        serializer = RoleCreateUpdateSerializer(role, data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        role = serializer.save()
        return Response(RoleSerializer(role).data)

    def delete(self, request, pk):
        role = self._get_role(pk)
        if not role:
            return Response({'detail': 'Роль не найдена.'}, status=status.HTTP_404_NOT_FOUND)
        role.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)  # успех, значит тело пустое


# Назначение роли пользователю

class AssignUserToRoleView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    def post(self, request, pk):
        try:
            role = Role.objects.get(pk=pk)
        except Role.DoesNotExist:
            return Response({'detail': 'Роль не найдена.'}, status=status.HTTP_404_NOT_FOUND)

        serializer = AssignRoleSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        user = CustomUser.objects.get(id=serializer.validated_data['user_id'])

        # атомарная операция: найти ИЛИ создать.
        user_role, created = UserRole.objects.get_or_create(user=user, role=role)

        if not created:
            return Response(
                {'detail': f'Пользователь уже имеет роль {role.name}.'},
                status=status.HTTP_200_OK,
            )
        return Response(
            {'detail': f'Роль {role.name} назначена пользователю {user.email}.'},
            status=status.HTTP_201_CREATED,
        )

    def delete(self, request, pk):
        try:
            role = Role.objects.get(pk=pk)
        except Role.DoesNotExist:
            return Response({'detail': 'Роль не найдена.'}, status=status.HTTP_404_NOT_FOUND)

        serializer = AssignRoleSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        # Удаляем все подходящие записи, возвращаем (кол-во, словарь)
        deleted, _ = UserRole.objects.filter(
            user_id=serializer.validated_data['user_id'], role=role
        ).delete()

        if not deleted:
            return Response({'detail': 'Роль у пользователя не найдена.'}, status=status.HTTP_404_NOT_FOUND)

        return Response({'detail': 'Роль снята с пользователя.'})


# Права роли: добавление и удаление

class RolePermissionsView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    def post(self, request, pk):
        try:
            role = Role.objects.get(pk=pk)
        except Role.DoesNotExist:
            return Response({'detail': 'Роль не найдена.'}, status=status.HTTP_404_NOT_FOUND)

        serializer = AddPermissionToRoleSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        permission = Permission.objects.get(pk=serializer.validated_data['permission_id'])
        _, created = RolePermission.objects.get_or_create(role=role, permission=permission)

        if not created:
            return Response({'detail': 'Право уже назначено этой роли.'}, status=status.HTTP_200_OK)

        return Response(
            {'detail': f'Право {permission} добавлено роли {role.name}.'},
            status=status.HTTP_201_CREATED,
        )

    def delete(self, request, pk):
        try:
            role = Role.objects.get(pk=pk)
        except Role.DoesNotExist:
            return Response({'detail': 'Роль не найдена.'}, status=status.HTTP_404_NOT_FOUND)

        serializer = AddPermissionToRoleSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        deleted, _ = RolePermission.objects.filter(
            role=role, permission_id=serializer.validated_data['permission_id']
        ).delete()

        if not deleted:
            return Response({'detail': 'Право у роли не найдено.'}, status=status.HTTP_404_NOT_FOUND)

        return Response({'detail': 'Право снято с роли.'})


# Права доступа: список и создание

class PermissionListCreateView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    def get(self, request):
        permissions = Permission.objects.select_related('resource')
        return Response(PermissionSerializer(permissions, many=True).data)

    def post(self, request):
        serializer = CreatePermissionSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        perm = serializer.save()
        return Response(PermissionSerializer(perm).data, status=status.HTTP_201_CREATED)


# Ресурсы

class ResourceListView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    def get(self, request):
        resources = Resource.objects.all()
        return Response(ResourceSerializer(resources, many=True).data)

    def post(self, request):
        serializer = ResourceSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        resource = serializer.save()
        return Response(ResourceSerializer(resource).data, status=status.HTTP_201_CREATED)


# Список пользователей (только для admin)

class UserListView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    def get(self, request):
        # Загружаем роли одним запросом для всех пользователей
        users = CustomUser.objects.prefetch_related('user_roles__role').all()
        return Response(UserProfileSerializer(users, many=True).data)
