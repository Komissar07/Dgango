"""Сериализаторы для товаров и категорий."""
from rest_framework import serializers
from .models import Category, Product


class CategorySerializer(serializers.ModelSerializer):
    """
    Сериализатор для модели Category.

    Используется для сериализации/десериализации категорий в API.
    """

    class Meta:
        model = Category
        fields = ["id", "name", "slug", "parent"]


class ProductSerializer(serializers.ModelSerializer):
    """
    Сериализатор для модели Product.

    При чтении возвращает полный объект category (CategorySerializer).
    При записи принимает category_id для установки категории.
    """

    category = CategorySerializer(read_only=True)
    category_id = serializers.PrimaryKeyRelatedField(
        queryset=Category.objects.all(), source="category", write_only=True
    )

    class Meta:
        model = Product
        fields = [
            "id",
            "name",
            "slug",
            "description",
            "price",
            "category",
            "category_id",
            "image",
            "is_active",
            "stock",
        ]

