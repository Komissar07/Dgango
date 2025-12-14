"""Конфигурация приложения reviews."""
from django.apps import AppConfig


class ReviewsConfig(AppConfig):
    """Конфигурация приложения для управления отзывами о товарах."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "reviews"

