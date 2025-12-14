from django.contrib.auth import get_user_model
from django.test import TestCase, Client
from django.urls import reverse

from products.models import Category, Product
from orders.models import Order

User = get_user_model()


class CheckoutFlowTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username="user", password="pass")
        cat = Category.objects.create(name="Hops", slug="hops")
        self.product = Product.objects.create(name="Citra", slug="citra", price=5, category=cat, stock=10)

    def test_checkout_creates_order_and_clears_cart(self):
        self.client.force_login(self.user)
        session = self.client.session
        session["cart"] = {str(self.product.id): 2}
        session.save()

        resp = self.client.post(
            reverse("checkout"),
            {
                "full_name": "John Doe",
                "phone": "+123",
                "city": "NY",
                "address": "Street 1",
                "payment_method": "debit",
            },
            follow=True,
        )
        self.assertEqual(resp.redirect_chain[-1][1], 302)
        self.assertEqual(Order.objects.count(), 1)
        order = Order.objects.first()
        self.assertEqual(order.items.count(), 1)
        self.assertEqual(float(order.total_price), 10.0)

        session = self.client.session
        self.assertFalse(session.get("cart"))

