from django.contrib.auth import get_user_model
from django.test import TestCase

from orders.models import Order
from products.models import Category, Product

User = get_user_model()


class ModelTests(TestCase):
    def test_category_creation(self):
        """Тест создания категории"""
        category = Category.objects.create(name="Hops", slug="hops")
        self.assertEqual(category.name, "Hops")
        self.assertEqual(str(category), "Hops")

    def test_product_creation(self):
        """Тест создания товара"""
        category = Category.objects.create(name="Hops", slug="hops")
        product = Product.objects.create(
            name="Citra",
            slug="citra",
            price=5,
            category=category,
            stock=10
        )
        self.assertEqual(product.name, "Citra")
        self.assertEqual(str(product), "Citra")

    def test_order_creation(self):
        """Тест создания заказа"""
        user = User.objects.create_user(username="testuser", password="testpass")
        order = Order.objects.create(
            user=user,
            shipping_address="Test Address",
            status="pending"
        )
        self.assertEqual(order.user.username, "testuser")
        self.assertEqual(str(order), f"Order #{order.id} ({user})")
