"""Представления для корзины покупок (веб и API)."""
from django.shortcuts import redirect, render
from django.views import View
from rest_framework import status, viewsets
from rest_framework.response import Response
from rest_framework.permissions import AllowAny

from products.models import Product
from .serializers import CartItemSerializer


class Cart:
    """
    Класс для управления корзиной покупок в сессии.

    Хранит данные корзины в сессии Django.
    Поддерживает добавление, изменение количества, удаление товаров.
    """

    session_key = "cart"

    def __init__(self, request):
        """
        Инициализирует корзину из сессии.

        Args:
            request: HTTP запрос с сессией
        """
        self.session = request.session
        self.data = self.session.get(self.session_key, {})

    def save(self):
        """Сохраняет данные корзины в сессию."""
        self.session[self.session_key] = self.data
        self.session.modified = True

    def add(self, product_id: int, quantity: int = 1):
        """
        Добавляет товар в корзину или увеличивает его количество.

        Args:
            product_id: ID товара
            quantity: Количество для добавления (по умолчанию 1)
        """
        self.data[str(product_id)] = self.data.get(str(product_id), 0) + quantity
        self.save()

    def set(self, product_id: int, quantity: int):
        """
        Устанавливает точное количество товара в корзине.

        Если quantity <= 0, товар удаляется из корзины.

        Args:
            product_id: ID товара
            quantity: Количество товара
        """
        if quantity <= 0:
            self.remove(product_id)
            return
        self.data[str(product_id)] = quantity
        self.save()

    def remove(self, product_id: int):
        """
        Удаляет товар из корзины.

        Args:
            product_id: ID товара для удаления
        """
        self.data.pop(str(product_id), None)
        self.save()

    def items(self):
        """
        Генерирует список товаров в корзине с их данными.

        Yields:
            dict: Словарь с ключами 'product', 'quantity', 'subtotal'
        """
        product_ids = self.data.keys()
        products = Product.objects.filter(id__in=product_ids).select_related('category')
        for product in products:
            yield {
                "product": product,
                "quantity": self.data.get(str(product.id), 0),
                "subtotal": product.price * self.data.get(str(product.id), 0),
            }

    def total(self):
        """
        Вычисляет общую стоимость корзины.

        Returns:
            Decimal: Общая стоимость всех товаров в корзине
        """
        return sum(item["subtotal"] for item in self.items())

    def clear(self):
        """Очищает корзину."""
        self.data = {}
        self.save()


class CartView(View):
    """
    Представление для отображения и управления корзиной (веб).

    GET: Отображает содержимое корзины.
    POST: Обрабатывает действия с товарами (добавление, изменение количества, удаление).
    """

    template_name = "cart.html"

    def get(self, request):
        """
        Отображает страницу корзины с товарами и общей стоимостью.

        Args:
            request: HTTP запрос

        Returns:
            HttpResponse с шаблоном корзины
        """
        cart = Cart(request)
        return render(request, self.template_name, {"cart_items": list(cart.items()), "cart_total": cart.total()})

    def post(self, request):
        """
        Обрабатывает действия с корзиной: удаление, изменение количества.

        Args:
            request: HTTP запрос с данными действия

        Returns:
            HttpResponse с редиректом на страницу корзины
        """
        cart = Cart(request)
        if request.POST.get("remove_id"):
            cart.remove(int(request.POST["remove_id"]))
        else:
            product_id = int(request.POST.get("product_id"))
            action = request.POST.get("action")
            if action == "increase":
                cart.add(product_id, 1)
            elif action == "decrease":
                current_q = cart.data.get(str(product_id), 1)
                cart.set(product_id, int(current_q) - 1)
            else:
                quantity = int(request.POST.get("quantity", 1))
                cart.set(product_id, quantity)
        return redirect("cart")


class CartViewSet(viewsets.ViewSet):
    """
    ViewSet для управления корзиной через REST API.

    Доступен всем пользователям (AllowAny).
    Поддерживает просмотр, добавление, обновление и удаление товаров.
    """

    permission_classes = [AllowAny]

    def list(self, request):
        """
        Возвращает список товаров в корзине.

        Args:
            request: HTTP запрос

        Returns:
            Response с сериализованными данными корзины
        """
        cart = Cart(request)
        serializer = CartItemSerializer(cart.items(), many=True)
        return Response(serializer.data)

    def create(self, request):
        """
        Добавляет товар в корзину.

        Args:
            request: HTTP запрос с product_id и quantity

        Returns:
            Response со статусом 201 Created
        """
        product_id = request.data.get("product_id")
        quantity = int(request.data.get("quantity", 1))
        Cart(request).add(int(product_id), quantity)
        return Response(status=status.HTTP_201_CREATED)

    def partial_update(self, request, pk=None):
        """
        Обновляет количество товара в корзине (PATCH).

        Args:
            request: HTTP запрос с quantity
            pk: ID товара для обновления

        Returns:
            Response с обновленными данными корзины
        """
        cart = Cart(request)
        quantity = request.data.get("quantity")
        
        if quantity is None:
            return Response(
                {"detail": "Поле 'quantity' обязательно."},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            quantity = int(quantity)
            if quantity <= 0:
                cart.remove(int(pk))
                return Response(status=status.HTTP_204_NO_CONTENT)
            
            cart.set(int(pk), quantity)
            # Возвращаем обновленный список товаров
            serializer = CartItemSerializer(cart.items(), many=True)
            return Response(serializer.data)
        except (ValueError, TypeError):
            return Response(
                {"detail": "Неверное значение quantity."},
                status=status.HTTP_400_BAD_REQUEST
            )

    def destroy(self, request, pk=None):
        """
        Удаляет товар из корзины.

        Args:
            request: HTTP запрос
            pk: ID товара для удаления

        Returns:
            Response со статусом 204 No Content
        """
        Cart(request).remove(int(pk))
        return Response(status=status.HTTP_204_NO_CONTENT)

