from django.test import TestCase
from products.models import Category, Product
from orders.models import Order, OrderItem
from django.contrib.auth import get_user_model

User = get_user_model()


class ProjectUtilsTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="testuser", password="testpass")
        self.category = Category.objects.create(name="Hops", slug="hops")
        self.product = Product.objects.create(
            name="Citra",
            slug="citra",
            price=5,
            category=self.category,
            stock=10
        )

    def test_model_save_methods(self):
        """Тест методов save моделей"""
        # Проверяем, что модели сохраняются корректно
        initial_count = Product.objects.count()
        new_product = Product.objects.create(
            name="Test Product",
            price=10,
            category=self.category,
            stock=5
        )
        self.assertEqual(Product.objects.count(), initial_count + 1)
        
        # Проверяем автоматическую генерацию slug
        self.assertEqual(new_product.slug, "test-product")

    def test_order_recalc_total(self):
        """Тест пересчета общей стоимости заказа"""
        order = Order.objects.create(
            user=self.user,
            shipping_address="Test Address"
        )
        OrderItem.objects.create(
            order=order,
            product=self.product,
            quantity=2,
            price=5
        )
        
        # Пересчитываем общую стоимость
        order.recalc_total()
        self.assertEqual(float(order.total_price), 10.0)