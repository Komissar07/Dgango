"""Конфигурация приложения orders."""
from django.apps import AppConfig


class OrdersConfig(AppConfig):
    """Конфигурация приложения для управления заказами."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "orders"

