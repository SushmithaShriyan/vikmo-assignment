from rest_framework import viewsets, status
from rest_framework.decorators import action, api_view
from rest_framework.response import Response
from django.db import transaction

from .models import Product, Inventory, Dealer, Order, OrderItem
from .serializers import (
    ProductSerializer,
    InventorySerializer,
    DealerSerializer,
    OrderSerializer,
    OrderItemSerializer
)

# -------------------------
# PRODUCT
# -------------------------
class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer


# -------------------------
# INVENTORY
# -------------------------
class InventoryViewSet(viewsets.ModelViewSet):
    queryset = Inventory.objects.all()
    serializer_class = InventorySerializer


# -------------------------
# DEALER
# -------------------------
class DealerViewSet(viewsets.ModelViewSet):
    queryset = Dealer.objects.all()
    serializer_class = DealerSerializer


# -------------------------
# ORDER
# -------------------------
class OrderViewSet(viewsets.ModelViewSet):
    queryset = Order.objects.all()
    serializer_class = OrderSerializer

    # CONFIRM ORDER
    @action(detail=True, methods=['post'])
    @transaction.atomic
    def confirm(self, request, pk=None):

        order = self.get_object()

        if order.status != 'DRAFT':
            return Response(
                {"error": "Only draft orders can be confirmed"},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Check stock
        for item in order.items.all():
            inventory = Inventory.objects.select_for_update().get(
                product=item.product
            )

            if inventory.stock < item.quantity:
                return Response({
                    "error": f"Insufficient stock for {item.product.name}. Available: {inventory.stock}, Requested: {item.quantity}"
                }, status=status.HTTP_400_BAD_REQUEST)

        # Deduct stock
        for item in order.items.all():
            inventory = Inventory.objects.select_for_update().get(
                product=item.product
            )
            inventory.stock -= item.quantity
            inventory.save()

        order.status = "CONFIRMED"
        order.save()

        return Response({"message": "Order confirmed successfully"})


    # DELIVER ORDER
    @action(detail=True, methods=['post'])
    @transaction.atomic
    def deliver(self, request, pk=None):

        order = self.get_object()

        if order.status != "CONFIRMED":
            return Response(
                {"error": "Only confirmed orders can be delivered"},
                status=status.HTTP_400_BAD_REQUEST
            )

        order.status = "DELIVERED"
        order.save()

        return Response({"message": "Order delivered successfully"})


# -------------------------
# ORDER ITEM
# -------------------------
class OrderItemViewSet(viewsets.ModelViewSet):
    queryset = OrderItem.objects.all()
    serializer_class = OrderItemSerializer


# -------------------------
# CHANNEL SYNC (NEW FEATURE)
# -------------------------
@api_view(['POST'])
@transaction.atomic
def channel_sync(request):

    """
    Channel Sync:
    - Create new products if not exists
    - Update existing products using SKU or external_id
    - Create inventory if product is new
    - Idempotent operation
    """

    products = request.data.get("products", [])

    if not isinstance(products, list):
        return Response(
            {"error": "products must be a list"},
            status=status.HTTP_400_BAD_REQUEST
        )

    created = 0
    updated = 0

    for item in products:

        sku = item.get("sku")
        external_id = item.get("external_id")

        product = Product.objects.filter(sku=sku).first()

        if not product and external_id:
            product = Product.objects.filter(external_id=external_id).first()

        if product:
            # UPDATE
            product.name = item.get("name", product.name)
            product.category = item.get("category", product.category)
            product.brand = item.get("brand", product.brand)
            product.price = item.get("price", product.price)
            product.external_id = external_id or product.external_id
            product.save()
            updated += 1

        else:
            # CREATE
            product = Product.objects.create(
                sku=sku,
                external_id=external_id,
                name=item.get("name"),
                category=item.get("category"),
                brand=item.get("brand"),
                price=item.get("price"),
                description=""
            )

            Inventory.objects.create(
                product=product,
                stock=item.get("stock", 0)
            )

            created += 1

    return Response({
        "message": "Channel sync completed",
        "created": created,
        "updated": updated
    })