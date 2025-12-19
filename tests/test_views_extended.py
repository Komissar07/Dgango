from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from products.models import Category, Product

User = get_user_model()


class ExtendedViewTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username="testuser", password="testpass")
        self.category = Category.objects.create(name="Hops", slug="hops")
        self.product = Product.objects.create(
            name="Citra", 
            slug="citra", 
            price=5, 
            category=self.category, 
            stock=10,
            description="Test description"
        )

    def test_home_page_with_search(self):
        """Тест главной страницы с поисковым запросом"""
        resp = self.client.get(reverse("home"), {"q": "Citra"})
        self.assertEqual(resp.status_code, 200)

    def test_home_page_with_sorting(self):
        """Тест главной страницы с сортировкой"""
        resp = self.client.get(reverse("home"), {"order": "price_asc"})
        self.assertEqual(resp.status_code, 200)
        
        resp = self.client.get(reverse("home"), {"order": "new"})
        self.assertEqual(resp.status_code, 200)

    def test_user_authentication_status(self):
        """Тест статуса аутентификации пользователя"""
        # Проверяем неавторизованного пользователя
        resp = self.client.get(reverse("home"))
        self.assertEqual(resp.status_code, 200)
        
        # Проверяем авторизованного пользователя
        self.client.force_login(self.user)
        resp = self.client.get(reverse("home"))
        self.assertEqual(resp.status_code, 200)