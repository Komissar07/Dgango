from django.test import TestCase, Client
from django.urls import reverse

from products.models import Category, Product


class CartViewTests(TestCase):
    def setUp(self):
        self.client = Client()
        cat = Category.objects.create(name="Hops", slug="hops")
        self.product = Product.objects.create(name="Citra", slug="citra", price=5, category=cat, stock=10)

    def test_add_and_total(self):
        resp = self.client.post(reverse("cart"), {"product_id": self.product.id, "action": "increase"})
        self.assertEqual(resp.status_code, 302)

        resp = self.client.get(reverse("cart"))
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.context["cart_total"], 5)
        items = resp.context["cart_items"]
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["quantity"], 1)

    def test_decrease_removes_item(self):
        session = self.client.session
        session["cart"] = {str(self.product.id): 1}
        session.save()

        self.client.post(reverse("cart"), {"product_id": self.product.id, "action": "decrease"})
        resp = self.client.get(reverse("cart"))
        self.assertFalse(resp.context["cart_items"])

