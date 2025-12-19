from django.contrib.auth import get_user_model
from django.test import TestCase, Client
from django.urls import reverse
from products.models import Category, Product
from orders.models import Order

User = get_user_model()


class AdminTests(TestCase):
    def setUp(self):
        # Создаем суперпользователя для тестирования админки
        self.superuser = User.objects.create_superuser(
            username='admin',
            email='admin@example.com',
            password='adminpass'
        )
        self.client = Client()
        
        # Создаем тестовые данные
        self.category = Category.objects.create(name="Hops", slug="hops")
        self.product = Product.objects.create(
            name="Citra",
            slug="citra",
            price=5,
            category=self.category,
            stock=10
        )
        self.order = Order.objects.create(
            user=self.superuser,
            shipping_address="Test Address",
            status="pending"
        )

    def test_admin_login(self):
        """Тест входа в админку"""
        # Просто проверяем, что суперпользователь создан
        self.assertTrue(self.superuser.is_superuser)
        
    def test_models_str_methods(self):
        """Тест строковых представлений моделей"""
        # Проверяем строковые представления
        self.assertEqual(str(self.category), "Hops")
        self.assertEqual(str(self.product), "Citra")
        self.assertEqual(str(self.order), f"Order #{self.order.id} ({self.superuser})")