from django.test import TestCase, Client
from django.urls import reverse

from products.models import Category, Product
from decimal import Decimal


class CartWebTests(TestCase):
    def setUp(self):
        self.client = Client()
        cat = Category.objects.create(name="Hops", slug="hops")
        self.product = Product.objects.create(
            name="Citra", 
            slug="citra", 
            price=Decimal('5.00'), 
            category=cat, 
            stock=10
        )
        self.product2 = Product.objects.create(
            name="Cascade", 
            slug="cascade", 
            price=Decimal('4.00'), 
            category=cat, 
            stock=5
        )

    def test_add_product_to_cart(self):
        """Тест добавления товара в корзину"""
        resp = self.client.post(
            reverse("cart"), 
            {"product_id": str(self.product.id), "action": "increase"}
        )
        self.assertEqual(resp.status_code, 302)  # Редирект на страницу корзины
        
        # Проверяем содержимое корзины
        resp = self.client.get(reverse("cart"))
        self.assertEqual(resp.status_code, 200)
        items = resp.context["cart_items"]
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["quantity"], 1)
        self.assertEqual(items[0]["product"], self.product)

    def test_increase_product_quantity(self):
        """Тест увеличения количества товара в корзине"""
        # Добавляем товар в корзину дважды
        self.client.post(
            reverse("cart"), 
            {"product_id": str(self.product.id), "action": "increase"}
        )
        self.client.post(
            reverse("cart"), 
            {"product_id": str(self.product.id), "action": "increase"}
        )
        
        resp = self.client.get(reverse("cart"))
        items = resp.context["cart_items"]
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["quantity"], 2)

    def test_decrease_product_quantity(self):
        """Тест уменьшения количества товара в корзине"""
        # Добавляем товар в корзину
        session = self.client.session
        session["cart"] = {str(self.product.id): 3}
        session.save()
        
        # Уменьшаем количество
        self.client.post(
            reverse("cart"), 
            {"product_id": str(self.product.id), "action": "decrease"}
        )
        
        resp = self.client.get(reverse("cart"))
        items = resp.context["cart_items"]
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["quantity"], 2)

    def test_remove_product_from_cart(self):
        """Тест удаления товара из корзины"""
        # Добавляем товар в корзину
        session = self.client.session
        session["cart"] = {str(self.product.id): 1}
        session.save()
        
        # Удаляем товар
        self.client.post(reverse("cart"), {"remove_id": str(self.product.id)})
        
        resp = self.client.get(reverse("cart"))
        items = resp.context["cart_items"]
        self.assertEqual(len(items), 0)

    def test_cart_total_calculation(self):
        """Тест расчета общей стоимости корзины"""
        # Добавляем два товара в корзину
        session = self.client.session
        session["cart"] = {str(self.product.id): 2, str(self.product2.id): 1}  # 2*Citra(5) + 1*Cascade(4) = 14
        session.save()
        
        resp = self.client.get(reverse("cart"))
        total = resp.context["cart_total"]
        self.assertEqual(float(total), 14.0)

    def test_set_product_quantity(self):
        """Тест установки точного количества товара в корзине"""
        # Добавляем товар в корзину
        session = self.client.session
        session["cart"] = {str(self.product.id): 1}
        session.save()
        
        # Устанавливаем точное количество
        self.client.post(
            reverse("cart"), 
            {"product_id": str(self.product.id), "quantity": "5"}
        )
        
        resp = self.client.get(reverse("cart"))
        items = resp.context["cart_items"]
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["quantity"], 5)
