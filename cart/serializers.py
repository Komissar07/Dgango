"""Сериализаторы для корзины покупок."""
from rest_framework import serializers


class CartItemSerializer(serializers.Serializer):
    """
    Сериализатор для позиции корзины.

    Сериализует товар, количество и подытог для каждой позиции корзины.
    """

    product = serializers.SerializerMethodField()
    quantity = serializers.IntegerField()
    subtotal = serializers.DecimalField(max_digits=10, decimal_places=2)

    def get_product(self, obj):
        """
        Возвращает упрощенное представление товара.

        Args:
            obj: Словарь с данными позиции корзины

        Returns:
            dict: Словарь с id, name и price товара
        """
        product = obj["product"]
        return {"id": product.id, "name": product.name, "price": product.price}

