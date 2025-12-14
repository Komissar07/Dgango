"""Конфигурация приложения products."""
from django.apps import AppConfig


class ProductsConfig(AppConfig):
    """Конфигурация приложения для управления товарами и категориями."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "products"

