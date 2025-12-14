from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from products.models import Category, Product
from orders.models import Order

User = get_user_model()


class ProductAPITests(APITestCase):
    def setUp(self):
        cat = Category.objects.create(name="Hops", slug="hops")
        Product.objects.create(name="Citra", slug="citra", price=5, category=cat, stock=10)

    def test_products_list(self):
        url = reverse("product-list")
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(resp.data["count"], 1)


class OrderAPITests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="user", password="pass")
        cat = Category.objects.create(name="Hops", slug="hops")
        self.product = Product.objects.create(name="Citra", slug="citra", price=5, category=cat, stock=10)

    def test_create_order(self):
        self.client.force_authenticate(self.user)
        url = reverse("orders-list")
        payload = {
            "shipping_address": "Addr",
            "items": [
                {"product": self.product.id, "quantity": 2, "price": "5.00"},
            ],
        }
        resp = self.client.post(url, payload, format="json")
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Order.objects.count(), 1)
        self.assertEqual(float(Order.objects.first().total_price), 10.0)

