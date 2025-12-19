from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from products.models import Category, Product
from orders.models import Order, OrderItem

User = get_user_model()


class OrderAPITests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="testuser", password="testpass")
        self.user2 = User.objects.create_user(username="otheruser", password="testpass")
        cat = Category.objects.create(name="Hops", slug="hops")
        self.product = Product.objects.create(name="Citra", slug="citra", price=5, category=cat, stock=10)
        
        # Создаем заказ для тестирования
        self.order = Order.objects.create(
            user=self.user,
            shipping_address="Test Address",
            status=Order.STATUS_PENDING,
            total_price=10
        )
        OrderItem.objects.create(
            order=self.order,
            product=self.product,
            quantity=2,
            price=5
        )

    def test_get_orders_list_authenticated(self):
        """Тест получения списка заказов авторизованным пользователем"""
        self.client.force_authenticate(user=self.user)
        url = reverse("orders-list")
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(len(resp.data['results']), 1)  # Изменено: доступ к пагинированным данным
        self.assertEqual(resp.data['results'][0]["id"], self.order.id)

    def test_get_orders_list_unauthenticated(self):
        """Тест получения списка заказов неавторизованным пользователем"""
        url = reverse("orders-list")
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_get_order_detail_owner(self):
        """Тест получения деталей заказа владельцем"""
        self.client.force_authenticate(user=self.user)
        url = reverse("orders-detail", kwargs={"pk": self.order.pk})
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(resp.data["id"], self.order.id)

    def test_get_order_detail_non_owner(self):
        """Тест получения деталей заказа не-владельцем"""
        self.client.force_authenticate(user=self.user2)
        url = reverse("orders-detail", kwargs={"pk": self.order.pk})
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, status.HTTP_404_NOT_FOUND)

    def test_create_order(self):
        """Тест создания заказа через API"""
        self.client.force_authenticate(user=self.user)
        url = reverse("orders-list")
        data = {
            "shipping_address": "New Address",
            "items": [
                {
                    "product": self.product.id,
                    "quantity": 1,
                    "price": "5.00"
                }
            ]
        }
        resp = self.client.post(url, data, format="json")
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Order.objects.count(), 2)  # Один уже был + новый
        self.assertEqual(Order.objects.exclude(id=self.order.id).first().total_price, 5)

    def test_cancel_order(self):
        """Тест отмены заказа через API"""
        self.client.force_authenticate(user=self.user)
        url = reverse("orders-detail", kwargs={"pk": self.order.pk})
        data = {"status": "cancelled"}
        resp = self.client.patch(url, data)
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.order.refresh_from_db()
        self.assertEqual(self.order.status, Order.STATUS_CANCELLED)

    def test_cancel_order_invalid_status(self):
        """Тест попытки отмены заказа с недопустимым статусом"""
        # Сначала меняем статус заказа на "delivered"
        self.order.status = Order.STATUS_DELIVERED
        self.order.save()
        
        self.client.force_authenticate(user=self.user)
        url = reverse("orders-detail", kwargs={"pk": self.order.pk})
        data = {"status": "cancelled"}
        resp = self.client.patch(url, data)
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)

    def test_delete_order_cancellation(self):
        """Тест удаления заказа (отмены) через API"""
        self.client.force_authenticate(user=self.user)
        url = reverse("orders-detail", kwargs={"pk": self.order.pk})
        resp = self.client.delete(url)
        self.assertEqual(resp.status_code, status.HTTP_204_NO_CONTENT)
        self.order.refresh_from_db()
        self.assertEqual(self.order.status, Order.STATUS_CANCELLED)

    def test_delete_order_cancellation_invalid_status(self):
        """Тест попытки отмены заказа с недопустимым статусом через DELETE"""
        # Сначала меняем статус заказа на "shipped"
        self.order.status = Order.STATUS_SHIPPED
        self.order.save()
        
        self.client.force_authenticate(user=self.user)
        url = reverse("orders-detail", kwargs={"pk": self.order.pk})
        resp = self.client.delete(url)
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)