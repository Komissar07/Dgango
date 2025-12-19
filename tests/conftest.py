import pytest
from django.contrib.auth import get_user_model

from products.models import Category, Product

User = get_user_model()


@pytest.fixture
def user():
    """Фикстура для создания пользователя"""
    return User.objects.create_user(
        username="testuser",
        password="testpass123",
        email="test@example.com"
    )


@pytest.fixture
def category():
    """Фикстура для создания категории"""
    return Category.objects.create(name="Hops", slug="hops")


@pytest.fixture
def product(category):
    """Фикстура для создания товара"""
    return Product.objects.create(
        name="Citra",
        slug="citra",
        price=5.00,
        category=category,
        stock=10
    )
