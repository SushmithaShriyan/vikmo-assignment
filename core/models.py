from django.db import models
from django.utils import timezone
import uuid


class Product(models.Model):
    external_id = models.CharField(
        max_length=50,
        unique=True,
        null=True,
        blank=True
    )

    sku = models.CharField(
        max_length=50,
        unique=True,
        db_index=True
    )

    name = models.CharField(max_length=255)

    category = models.CharField(max_length=100)

    brand = models.CharField(max_length=100)

    vehicle_fitment = models.CharField(max_length=100)

    description = models.TextField()

    price = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def __str__(self):
        return self.name


class Inventory(models.Model):

    product = models.OneToOneField(
        Product,
        on_delete=models.PROTECT,
        related_name='inventory'
    )

    stock = models.PositiveIntegerField(default=0)

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def __str__(self):
        return f"{self.product.name} - {self.stock}"


class Dealer(models.Model):

    dealer_code = models.CharField(
        max_length=20,
        unique=True
    )

    name = models.CharField(
        max_length=255
    )

    email = models.EmailField(
        unique=True
    )

    phone = models.CharField(
        max_length=20
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return self.name


class Order(models.Model):

    STATUS_CHOICES = (
        ('DRAFT', 'Draft'),
        ('CONFIRMED', 'Confirmed'),
        ('DELIVERED', 'Delivered'),
    )

    order_number = models.CharField(
        max_length=50,
        unique=True,
        blank=True
    )

    dealer = models.ForeignKey(
        Dealer,
        on_delete=models.PROTECT,
        related_name='orders'
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='DRAFT'
    )

    total_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def save(self, *args, **kwargs):

        if not self.order_number:
            today = timezone.now().strftime("%Y%m%d")
            unique_part = str(uuid.uuid4().int)[:4]
            self.order_number = f"ORD-{today}-{unique_part}"

        super().save(*args, **kwargs)

    def __str__(self):
        return self.order_number


class OrderItem(models.Model):

    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name='items'
    )

    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT
    )

    quantity = models.PositiveIntegerField()

    unit_price = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    line_total = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
    )

    def save(self, *args, **kwargs):
        self.line_total = self.quantity * self.unit_price
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.order.order_number} - {self.product.name}"