from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    ProductViewSet,
    InventoryViewSet,
    DealerViewSet,
    OrderViewSet,
    OrderItemViewSet,
    channel_sync
)

router = DefaultRouter()
router.register(r'products', ProductViewSet)
router.register(r'inventory', InventoryViewSet)
router.register(r'dealers', DealerViewSet)
router.register(r'orders', OrderViewSet)
router.register(r'order-items', OrderItemViewSet)

urlpatterns = [
    path('', include(router.urls)),

    # 🔥 IMPORTANT: add trailing slash correctly
    path('sync/channel/', channel_sync),
]