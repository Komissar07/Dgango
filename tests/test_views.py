from django.contrib.auth import get_user_model
from django.test import TestCase, Client
from django.urls import reverse

from products.models import Category, Product

User = get_user_model()


class HomeViewTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.category = Category.objects.create(name="Hops", slug="hops")
        self.product1 = Product.objects.create(
            name="Citra", 
            slug="citra", 
            price=5, 
            category=self.category, 
            stock=10
        )
        self.product2 = Product.objects.create(
            name="Cascade", 
            slug="cascade", 
            price=4, 
            category=self.category, 
            stock=5
        )

    def test_home_page(self):
        """Тест главной страницы"""
        resp = self.client.get(reverse("home"))
        self.assertEqual(resp.status_code, 200)
        self.assertTemplateUsed(resp, "home.html")
        # Проверяем, что все товары отображаются
        names = [p.name for p in resp.context["page_obj"]]
        self.assertIn("Citra", names)
        self.assertIn("Cascade", names)

    def test_search_functionality(self):
        """Тест функции поиска на главной странице"""
        resp = self.client.get(reverse("home"), {"q": "Citra"})
        self.assertEqual(resp.status_code, 200)
        names = [p.name for p in resp.context["page_obj"]]
        self.assertIn("Citra", names)
        self.assertNotIn("Cascade", names)

    def test_ordering_functionality(self):
        """Тест функции сортировки на главной странице"""
        # Сортировка по цене по возрастанию
        resp = self.client.get(reverse("home"), {"order": "price_asc"})
        prices = [p.price for p in resp.context["page_obj"]]
        self.assertEqual(prices, sorted(prices))
        
        # Сортировка по цене по убыванию
        resp = self.client.get(reverse("home"), {"order": "price_desc"})
        prices = [p.price for p in resp.context["page_obj"]]
        self.assertEqual(prices, sorted(prices, reverse=True))


class CartClassTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.category = Category.objects.create(name="Hops", slug="hops")
        self.product = Product.objects.create(
            name="Citra", 
            slug="citra", 
            price=5, 
            category=self.category, 
            stock=10
        )

    def test_cart_add_item(self):
        """Тест добавления товара в корзину"""
        from cart.views import Cart
        cart = Cart(self.client)
        cart.add(self.product.id, 2)
        self.assertEqual(cart.data[str(self.product.id)], 2)

    def test_cart_set_item(self):
        """Тест установки количества товара в корзине"""
        from cart.views import Cart
        cart = Cart(self.client)
        cart.set(self.product.id, 3)
        self.assertEqual(cart.data[str(self.product.id)], 3)
        
        # Установка количества <= 0 должна удалить товар
        cart.set(self.product.id, 0)
        self.assertNotIn(str(self.product.id), cart.data)

    def test_cart_remove_item(self):
        """Тест удаления товара из корзины"""
        from cart.views import Cart
        cart = Cart(self.client)
        cart.add(self.product.id, 1)
        self.assertIn(str(self.product.id), cart.data)
        
        cart.remove(self.product.id)
        self.assertNotIn(str(self.product.id), cart.data)

    def test_cart_items(self):
        """Тест получения товаров из корзины"""
        from cart.views import Cart
        cart = Cart(self.client)
        cart.add(self.product.id, 2)
        
        items = list(cart.items())
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["product"], self.product)
        self.assertEqual(items[0]["quantity"], 2)
        self.assertEqual(float(items[0]["subtotal"]), 10.0)  # 2 * 5

    def test_cart_total(self):
        """Тест расчета общей стоимости корзины"""
        from cart.views import Cart
        cart = Cart(self.client)
        cart.add(self.product.id, 2)
        
        total = cart.total()
        self.assertEqual(float(total), 10.0)  # 2 * 5

    def test_cart_clear(self):
        """Тест очистки корзины"""
        from cart.views import Cart
        cart = Cart(self.client)
        cart.add(self.product.id, 1)
        self.assertTrue(cart.data)
        
        cart.clear()
        self.assertFalse(cart.data)