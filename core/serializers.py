from rest_framework import serializers
from .models import (
    Product,
    Inventory,
    Dealer,
    Order,
    OrderItem
)


class ProductSerializer(serializers.ModelSerializer):
    stock = serializers.IntegerField(
        source='inventory.stock',
        read_only=True
    )

    class Meta:
        model = Product
        fields = '__all__'


class InventorySerializer(serializers.ModelSerializer):

    product_name = serializers.CharField(
        source='product.name',
        read_only=True
    )

    class Meta:
        model = Inventory
        fields = '__all__'


class DealerSerializer(serializers.ModelSerializer):

    class Meta:
        model = Dealer
        fields = '__all__'


class OrderItemSerializer(serializers.ModelSerializer):

    class Meta:
        model = OrderItem
        fields = '__all__'


class OrderSerializer(serializers.ModelSerializer):

    items = OrderItemSerializer(
        many=True,
        read_only=True
    )

    class Meta:
        model = Order
        fields = '__all__'