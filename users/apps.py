"""Конфигурация приложения users."""
from django.apps import AppConfig


class UsersConfig(AppConfig):
    """Конфигурация приложения для управления пользователями и аутентификацией."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "users"

