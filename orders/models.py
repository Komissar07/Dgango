"""Модели для управления заказами."""
from django.conf import settings
from django.db import models
from products.models import Product


class Order(models.Model):
    """
    Модель заказа.

    Хранит информацию о заказе пользователя: статус, общую стоимость,
    адрес доставки и связанные товары через OrderItem.

    Attributes:
        user: Пользователь, создавший заказ
        status: Статус заказа (pending, paid, shipped, delivered, cancelled)
        total_price: Общая стоимость заказа
        shipping_address: Адрес доставки
        created_at: Дата создания заказа
        updated_at: Дата последнего обновления
    """

    STATUS_PENDING = "pending"
    STATUS_PAID = "paid"
    STATUS_SHIPPED = "shipped"
    STATUS_DELIVERED = "delivered"
    STATUS_CANCELLED = "cancelled"

    STATUS_CHOICES = [
        (STATUS_PENDING, "Pending"),
        (STATUS_PAID, "Paid"),
        (STATUS_SHIPPED, "Shipped"),
        (STATUS_DELIVERED, "Delivered"),
        (STATUS_CANCELLED, "Cancelled"),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="orders")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING)
    total_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    shipping_address = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def recalc_total(self):
        """
        Пересчитывает общую стоимость заказа на основе позиций.

        Сохраняет только поле total_price для оптимизации.
        """
        total = sum(item.price * item.quantity for item in self.items.all())
        self.total_price = total
        self.save(update_fields=["total_price"])

    def __str__(self):
        """
        Возвращает строковое представление заказа.

        Returns:
            Строка вида "Order #<id> (<username>)"
        """
        return f"Order #{self.id} ({self.user})"


class OrderItem(models.Model):
    """
    Модель позиции заказа.

    Хранит информацию о товаре в заказе: товар, количество и цену
    на момент заказа (snapshot для истории).

    Attributes:
        order: Заказ, к которому относится позиция
        product: Товар
        quantity: Количество товара
        price: Цена товара на момент заказа (snapshot)
    """

    order = models.ForeignKey(Order, related_name="items", on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField()
    price = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        """
        Возвращает строковое представление позиции заказа.

        Returns:
            Строка вида "<product_name> x<quantity>"
        """
        return f"{self.product} x{self.quantity}"

