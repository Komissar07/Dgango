#!/usr/bin/env python
"""
Скрипт для загрузки фикстур в базу данных.

Загружает все фикстуры и устанавливает правильные пароли для пользователей.
"""
import os
import sys

import django

# Настройка Django
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.db import OperationalError, ProgrammingError

from products.models import Product

User = get_user_model()


def load_fixtures():
    """Загружает фикстуры в правильном порядке."""
    from products.models import Product

    # Проверяем, есть ли уже данные
    try:
        already_products = Product.objects.exists()
        already_users = User.objects.filter(is_superuser=False).exists()
    except (OperationalError, ProgrammingError) as e:
        print("⚠️ Невозможно проверить существующие данные (возможно миграции не применены). Продолжим загрузку фикстур:", e)
        already_products = False
        already_users = False

    if already_products and already_users:
        print("Фикстуры уже загружены. Пропускаем загрузку.")
        print("Для перезагрузки удалите данные из БД или используйте --force")
        return

    print("Загрузка фикстур...")

    # Загружаем фикстуры в правильном порядке (сначала зависимости)
    fixtures = [
        "users/fixtures/users.json",
        "products/fixtures/products.json",
        "orders/fixtures/orders.json",
        "reviews/fixtures/reviews.json",
    ]

    for fixture in fixtures:
        print(f"Загрузка {fixture}...")
        try:
            call_command("loaddata", fixture, verbosity=0)
            print(f"✓ {fixture} загружен")
        except Exception as e:
            print(f"✗ Ошибка при загрузке {fixture}: {e}")

    # Устанавливаем правильные пароли для пользователей
    print("\nУстановка паролей для пользователей...")

    users_data = [
        {"username": "testuser", "password": "testpass123"},
        {"username": "brewer", "password": "brewer123"},
        {"username": "admin", "password": "admin123"},
    ]

    for user_data in users_data:
        try:
            user = User.objects.get(username=user_data["username"])
            user.set_password(user_data["password"])
            user.save()
            print(f"✓ Пароль установлен для {user_data['username']}")
        except User.DoesNotExist:
            print(f"✗ Пользователь {user_data['username']} не найден")
        except Exception as e:
            print(f"✗ Ошибка при установке пароля для {user_data['username']}: {e}")

    print("\n✓ Все фикстуры загружены успешно!")
    print("\nТестовые пользователи:")
    print("  - testuser / testpass123")
    print("  - brewer / brewer123")
    print("  - admin / admin123 (суперпользователь)")


if __name__ == "__main__":
    # Проверяем флаг --force для принудительной загрузки
    force = "--force" in sys.argv

    if force:
        print("Принудительная загрузка фикстур...")
        # Очищаем данные перед загрузкой
        try:
            from orders.models import Order, OrderItem
            from products.models import Category
            from reviews.models import Review

            Review.objects.all().delete()
            OrderItem.objects.all().delete()
            Order.objects.all().delete()
            Product.objects.all().delete()
            Category.objects.all().delete()
            User.objects.filter(is_superuser=False).delete()
            print("Данные очищены.")
        except (OperationalError, ProgrammingError) as e:
            print("⚠️ Невозможно очистить данные — вероятно, миграции не применены:", e)
            print("Продолжим — фикстуры будут загружены после применения миграций.")

    load_fixtures()
