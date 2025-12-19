from django.test import TestCase, Client
from django.urls import reverse

from products.models import Category, Product


class ProductDetailViewTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.category = Category.objects.create(name="Hops", slug="hops")
        self.product = Product.objects.create(
            name="Citra", 
            slug="citra", 
            price=5, 
            category=self.category, 
            stock=10,
            description="Превосходные ароматные хмельные шишки с цитрусовыми нотками"
        )

    def test_product_detail_page(self):
        """Тест страницы детального просмотра товара"""
        # Используем правильный URL путь для детального просмотра товара
        resp = self.client.get(f"/products/{self.product.slug}/")
        self.assertEqual(resp.status_code, 200)
        self.assertTemplateUsed(resp, "product_detail.html")
        # Проверяем содержимое страницы
        self.assertContains(resp, self.product.name)
        self.assertContains(resp, self.product.description)

    def test_product_detail_page_not_found(self):
        """Тест страницы детального просмотра товара с несуществующим slug"""
        resp = self.client.get("/products/non-existent/")
        self.assertEqual(resp.status_code, 404)