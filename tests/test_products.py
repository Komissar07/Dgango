from django.test import TestCase, Client
from django.urls import reverse
from products.models import Category, Product


class ProductListViewTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.hops = Category.objects.create(name="Hops", slug="hops")
        self.malts = Category.objects.create(name="Malts", slug="malts")
        self.product1 = Product.objects.create(
            name="Citra", 
            slug="citra", 
            price=5, 
            category=self.hops, 
            stock=10
        )
        self.product2 = Product.objects.create(
            name="Pilsner Malt", 
            slug="pilsner", 
            price=3, 
            category=self.malts, 
            stock=5
        )

    def test_home_lists_products(self):
        """Тест отображения товаров на главной странице"""
        resp = self.client.get(reverse("home"))
        self.assertEqual(resp.status_code, 200)
        self.assertTemplateUsed(resp, "home.html")
        names = [p.name for p in resp.context["page_obj"]]
        self.assertIn("Citra", names)
        self.assertIn("Pilsner Malt", names)

    def test_filter_by_category(self):
        """Тест фильтрации товаров по категории"""
        resp = self.client.get(reverse("home"), {"category": "hops"})
        names = [p.name for p in resp.context["page_obj"]]
        self.assertIn("Citra", names)
        if "Pilsner Malt" in names:
            self.fail("Filter by category is not working properly")

    def test_sort_by_price_desc(self):
        """Тест сортировки товаров по убыванию цены"""
        resp = self.client.get(reverse("home"), {"order": "price_desc"})
        prices = [p.price for p in resp.context["page_obj"]]
        self.assertEqual(prices, sorted(prices, reverse=True))