"""Конфигурация приложения cart."""
from django.apps import AppConfig


class CartConfig(AppConfig):
    """Конфигурация приложения для управления корзиной покупок."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "cart"

