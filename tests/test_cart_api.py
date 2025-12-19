from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from products.models import Category, Product


class CartAPITests(APITestCase):
    def setUp(self):
        cat = Category.objects.create(name="Hops", slug="hops")
        self.product = Product.objects.create(name="Citra", slug="citra", price=5, category=cat, stock=10)
        self.product2 = Product.objects.create(name="Cascade", slug="cascade", price=4, category=cat, stock=5)

    def test_get_empty_cart(self):
        """Тест получения пустой корзины через API"""
        url = reverse("cart-list")
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(len(resp.data), 0)

    def test_add_product_to_cart_api(self):
        """Тест добавления товара в корзину через API"""
        url = reverse("cart-list")
        data = {"product_id": self.product.id, "quantity": 2}
        resp = self.client.post(url, data)
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED)
        
        # Проверяем содержимое корзины
        resp = self.client.get(url)
        self.assertEqual(len(resp.data), 1)
        self.assertEqual(resp.data[0]["quantity"], 2)
        self.assertEqual(resp.data[0]["product"]["id"], self.product.id)

    def test_update_product_quantity_api(self):
        """Тест обновления количества товара в корзине через API"""
        # Сначала добавляем товар
        url = reverse("cart-list")
        self.client.post(url, {"product_id": self.product.id, "quantity": 1})
        
        # Обновляем количество
        url = reverse("cart-detail", kwargs={"pk": self.product.id})
        data = {"quantity": 3}
        resp = self.client.patch(url, data)
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        
        # Проверяем обновленное содержимое корзины
        resp = self.client.get(reverse("cart-list"))
        self.assertEqual(len(resp.data), 1)
        self.assertEqual(resp.data[0]["quantity"], 3)

    def test_remove_product_from_cart_api(self):
        """Тест удаления товара из корзины через API"""
        # Сначала добавляем товар
        url = reverse("cart-list")
        self.client.post(url, {"product_id": self.product.id, "quantity": 1})
        
        # Удаляем товар
        url = reverse("cart-detail", kwargs={"pk": self.product.id})
        resp = self.client.delete(url)
        self.assertEqual(resp.status_code, status.HTTP_204_NO_CONTENT)
        
        # Проверяем, что корзина пуста
        resp = self.client.get(reverse("cart-list"))
        self.assertEqual(len(resp.data), 0)

    def test_decrease_to_zero_removes_item(self):
        """Тест, что уменьшение количества до нуля удаляет товар из корзины"""
        # Сначала добавляем товар
        url = reverse("cart-list")
        self.client.post(url, {"product_id": self.product.id, "quantity": 2})
        
        # Уменьшаем количество до 0
        url = reverse("cart-detail", kwargs={"pk": self.product.id})
        data = {"quantity": 0}
        resp = self.client.patch(url, data)
        self.assertEqual(resp.status_code, status.HTTP_204_NO_CONTENT)
        
        # Проверяем, что корзина пуста
        resp = self.client.get(reverse("cart-list"))
        self.assertEqual(len(resp.data), 0)