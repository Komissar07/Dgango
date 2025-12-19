"""Сериализаторы для отзывов."""
from rest_framework import serializers

from .models import Review


class ReviewSerializer(serializers.ModelSerializer):
    """
    Сериализатор для модели Review.

    Пользователь отображается как строка (username), автоматически устанавливается при создании.
    Валидирует рейтинг в диапазоне 1-5.
    """

    user = serializers.StringRelatedField(read_only=True)
    rating = serializers.IntegerField(min_value=1, max_value=5)

    class Meta:
        model = Review
        fields = ["id", "product", "user", "rating", "comment", "created_at"]
        read_only_fields = ["user", "created_at"]
