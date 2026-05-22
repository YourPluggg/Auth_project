"""
Мокаем наши БД, в ней не содержатся таблицы - данные храним прямо в Python-списках в памяти.
"""

from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.access_control.permissions import require_permission

# Тестовые данные

MOCK_PRODUCTS = [
    {'id': 1, 'name': 'Ноутбук Lenovo ThinkPad X1',      'price': 120000, 'stock': 15},
    {'id': 2, 'name': 'Монитор Samsung 27"',              'price': 45000,  'stock': 30},
    {'id': 3, 'name': 'Клавиатура Logitech MX Keys',      'price': 12000,  'stock': 50},
    {'id': 4, 'name': 'Мышь Logitech MX Master 3',        'price': 8500,   'stock': 60},
    {'id': 5, 'name': 'Веб-камера Logitech C920',         'price': 7000,   'stock': 25},
]

MOCK_ORDERS = [
    {'id': 1001, 'customer': 'Иванов Иван',    'product_id': 1, 'quantity': 2, 'status': 'pending',    'total': 240000},
    {'id': 1002, 'customer': 'Петрова Мария',  'product_id': 3, 'quantity': 5, 'status': 'processing', 'total': 60000},
    {'id': 1003, 'customer': 'Сидоров Алексей','product_id': 2, 'quantity': 1, 'status': 'delivered',  'total': 45000},
    {'id': 1004, 'customer': 'Козлова Анна',   'product_id': 4, 'quantity': 3, 'status': 'pending',    'total': 25500},
]


# Товары

class ProductListView(APIView):
    permission_classes = [IsAuthenticated, require_permission('products', 'read')]

    def get(self, request):
        return Response({'count': len(MOCK_PRODUCTS), 'results': MOCK_PRODUCTS})


class ProductCreateView(APIView):
    permission_classes = [IsAuthenticated, require_permission('products', 'create')]

    def post(self, request):
        data = request.data
        # Возвращаем созданный продукт с пометкой
        mock_created = {
            'id': 99,
            'name': data.get('name', 'Новый продукт'),
            'price': data.get('price', 0),
            'stock': data.get('stock', 0),
            '_note': '[Mock] Продукт не сохранён в БД.',
        }
        return Response(mock_created, status=201)


class ProductDetailView(APIView):
    def get_permissions(self):
        """
        Вызываем этот метод чтобы получить список permission-классов.
        Возвращаем разные классы для разных HTTP-методов.
        """
        if self.request.method == 'GET':
            return [IsAuthenticated(), require_permission('products', 'read')()]
        elif self.request.method in ('PUT', 'PATCH'):
            return [IsAuthenticated(), require_permission('products', 'update')()]
        elif self.request.method == 'DELETE':
            return [IsAuthenticated(), require_permission('products', 'delete')()]
        return super().get_permissions()

    def get(self, request, pk):
        # Ищем продукт по ID в списке
        product = next((p for p in MOCK_PRODUCTS if p['id'] == pk), None)
        if not product:
            return Response({'detail': 'Продукт не найден.'}, status=404)
        return Response(product)

    def put(self, request, pk):
        product = next((p for p in MOCK_PRODUCTS if p['id'] == pk), None)
        if not product:
            return Response({'detail': 'Продукт не найден.'}, status=404)
        # Объединяем существующие данные с обновлёнными
        mock_updated = {**product, **request.data, '_note': '[Mock] Изменения не сохранены в БД.'}
        return Response(mock_updated)

    def delete(self, request, pk):
        product = next((p for p in MOCK_PRODUCTS if p['id'] == pk), None)
        if not product:
            return Response({'detail': 'Продукт не найден.'}, status=404)
        return Response({'detail': f'[Mock] Продукт {pk} удалён.'})


# Заказы

class OrderListView(APIView):
    permission_classes = [IsAuthenticated, require_permission('orders', 'read')]

    def get(self, request):
        return Response({'count': len(MOCK_ORDERS), 'results': MOCK_ORDERS})


class OrderCreateView(APIView):
    permission_classes = [IsAuthenticated, require_permission('orders', 'create')]

    def post(self, request):
        data = request.data
        mock_created = {
            'id': 9999,
            'customer': data.get('customer', 'Неизвестный'),
            'product_id': data.get('product_id', 1),
            'quantity': data.get('quantity', 1),
            'status': 'pending',
            '_note': '[Mock] Заказ не сохранён в БД.',
        }
        return Response(mock_created, status=201)


class OrderDetailView(APIView):
    def get_permissions(self):
        if self.request.method == 'GET':
            return [IsAuthenticated(), require_permission('orders', 'read')()]
        elif self.request.method in ('PUT', 'PATCH'):
            return [IsAuthenticated(), require_permission('orders', 'update')()]
        elif self.request.method == 'DELETE':
            return [IsAuthenticated(), require_permission('orders', 'delete')()]
        return super().get_permissions()

    def get(self, request, pk):
        order = next((o for o in MOCK_ORDERS if o['id'] == pk), None)
        if not order:
            return Response({'detail': 'Заказ не найден.'}, status=404)
        return Response(order)

    def put(self, request, pk):
        order = next((o for o in MOCK_ORDERS if o['id'] == pk), None)
        if not order:
            return Response({'detail': 'Заказ не найден.'}, status=404)
        mock_updated = {**order, **request.data, '_note': '[Mock] Изменения не сохранены в БД.'}
        return Response(mock_updated)

    def delete(self, request, pk):
        order = next((o for o in MOCK_ORDERS if o['id'] == pk), None)
        if not order:
            return Response({'detail': 'Заказ не найден.'}, status=404)
        return Response({'detail': f'[Mock] Заказ {pk} удалён.'})
