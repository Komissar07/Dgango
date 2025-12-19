"""Модели для отзывов о товарах."""
from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from products.models import Product


class Review(models.Model):
    """
    Модель отзыва о товаре.

    Пользователь может оставить только один отзыв на товар (unique_together).
    Хранит рейтинг (1-5) и комментарий.

    Attributes:
        product: Товар, на который оставлен отзыв
        user: Пользователь, оставивший отзыв
        rating: Рейтинг товара (1-5)
        comment: Текстовый комментарий
        created_at: Дата создания отзыва
    """

    product = models.ForeignKey(Product, related_name="reviews", on_delete=models.CASCADE)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, related_name="reviews", on_delete=models.CASCADE)
    rating = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("product", "user")
        ordering = ["-created_at"]

    def __str__(self):
        """
        Возвращает строковое представление отзыва.

        Returns:
            Строка вида "<product_name> (<rating>)"
        """
        return f"{self.product} ({self.rating})"
