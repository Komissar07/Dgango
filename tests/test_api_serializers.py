from django.contrib.auth import get_user_model
from django.test import TestCase

from orders.serializers import OrderSerializer
from products.models import Category, Product
from products.serializers import CategorySerializer, ProductSerializer

User = get_user_model()


class APISerializerTests(TestCase):
    def setUp(self):
        self.category = Category.objects.create(name="Hops", slug="hops")
        self.user = User.objects.create_user(username="testuser", password="testpass")

    def test_category_serializer(self):
        """Тест сериализатора категорий"""
        serializer = CategorySerializer(self.category)
        self.assertEqual(serializer.data['name'], "Hops")
        self.assertEqual(serializer.data['slug'], "hops")

    def test_product_serializer(self):
        """Тест сериализатора товаров"""
        product = Product.objects.create(
            name="Citra",
            slug="citra",
            price=5,
            category=self.category,
            stock=10
        )
        serializer = ProductSerializer(product)
        self.assertEqual(serializer.data['name'], "Citra")
        self.assertEqual(serializer.data['price'], "5.00")

    def test_order_serializer_context(self):
        """Тест контекста сериализатора заказов"""
        OrderSerializer(context={'request': None})
        # Просто проверяем, что serializer создается без ошибок
        self.assertTrue(True)
