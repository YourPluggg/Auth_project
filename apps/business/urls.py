"""
Маршруты бизнес-объектов.

Итоговые URL:
  GET         /api/products/          — список продуктов (нужен products:read)
  POST        /api/products/create/   — создать продукт (нужен products:create)
  GET/PUT/DEL /api/products/<pk>/     — продукт по ID (нужен read/update/delete)
  GET         /api/orders/            — список заказов (нужен orders:read)
  POST        /api/orders/create/     — создать заказ (нужен orders:create)
  GET/PUT/DEL /api/orders/<pk>/       — заказ по ID (нужен read/update/delete)
"""

from django.urls import path
from apps.business.views import (
    ProductListView, ProductCreateView, ProductDetailView,
    OrderListView, OrderCreateView, OrderDetailView,
)

urlpatterns = [
    # Продукты
    path('products/', ProductListView.as_view(), name='products-list'),
    path('products/create/', ProductCreateView.as_view(), name='products-create'),
    path('products/<int:pk>/', ProductDetailView.as_view(), name='products-detail'),

    # Заказы
    path('orders/', OrderListView.as_view(), name='orders-list'),
    path('orders/create/', OrderCreateView.as_view(), name='orders-create'),
    path('orders/<int:pk>/', OrderDetailView.as_view(), name='orders-detail'),
]
