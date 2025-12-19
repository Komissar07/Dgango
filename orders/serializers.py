"""Сериализаторы для заказов."""
from django.db import transaction
from rest_framework import serializers

from .models import Order, OrderItem


class OrderItemSerializer(serializers.ModelSerializer):
    """
    Сериализатор для модели OrderItem.

    Используется для сериализации позиций заказа.
    """

    class Meta:
        model = OrderItem
        fields = ["id", "product", "quantity", "price"]


class OrderSerializer(serializers.ModelSerializer):
    """
    Сериализатор для модели Order.

    Включает вложенные позиции заказа (OrderItemSerializer).
    При создании автоматически пересчитывает общую стоимость.
    """

    items = OrderItemSerializer(many=True)

    class Meta:
        model = Order
        fields = ["id", "status", "total_price", "shipping_address", "created_at", "items"]
        read_only_fields = ["status", "total_price", "created_at"]

    def create(self, validated_data):
        """
        Создает заказ с позициями и пересчитывает общую стоимость.
        Использует транзакцию для атомарности операции.

        Args:
            validated_data: Валидированные данные заказа

        Returns:
            Созданный объект Order
        """
        items_data = validated_data.pop("items", [])
        with transaction.atomic():
            order = Order.objects.create(**validated_data)
            for item in items_data:
                product = item["product"]
                quantity = item["quantity"]
                # Проверяем наличие товара на складе
                if quantity > product.stock:
                    raise serializers.ValidationError(
                        f"Недостаточно товара {product.name} на складе. Доступно: {product.stock}"
                    )
                OrderItem.objects.create(order=order, **item)
                # Уменьшаем остаток на складе
                product.stock -= quantity
                product.save()
            order.recalc_total()
        return order
