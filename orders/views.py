"""Представления для заказов (веб и API)."""
from django.contrib import messages
from django.db import transaction
from django.shortcuts import redirect, render
from django.views import View
from rest_framework import permissions, status, viewsets
from rest_framework.response import Response

from cart.views import Cart
from .forms import CheckoutForm
from .models import Order, OrderItem
from .serializers import OrderSerializer
from .utils import send_order_confirmation_email, send_order_notification_to_admin


class IsOwner(permissions.BasePermission):
    """
    Разрешение для проверки владельца объекта.

    Позволяет доступ только если пользователь является владельцем заказа.
    """

    def has_object_permission(self, request, view, obj):
        """
        Проверяет, является ли пользователь владельцем заказа.

        Args:
            request: HTTP запрос
            view: ViewSet представление
            obj: Объект заказа

        Returns:
            True если пользователь владелец, иначе False
        """
        return obj.user == request.user


class OrderViewSet(viewsets.ModelViewSet):
    """
    ViewSet для управления заказами через REST API.

    Пользователи могут видеть и изменять только свои заказы.
    Требует аутентификации.
    Поддерживает обновление статуса (PATCH) и отмену заказа (DELETE).
    """

    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwner]

    def get_queryset(self):
        """
        Возвращает queryset заказов текущего пользователя.

        Returns:
            QuerySet заказов пользователя с оптимизацией через prefetch_related
        """
        return Order.objects.filter(user=self.request.user).prefetch_related("items")

    def perform_create(self, serializer):
        """
        Сохраняет заказ с автоматической установкой пользователя.
        Отправляет email уведомления после создания заказа.

        Args:
            serializer: Сериализатор заказа
        """
        order = serializer.save(user=self.request.user)
        # Отправляем email уведомления
        send_order_confirmation_email(order)
        send_order_notification_to_admin(order)

    def update(self, request, *args, **kwargs):
        """
        Обновляет заказ (PATCH/PUT).

        Разрешает изменение только статуса заказа.
        Пользователь может отменить заказ (статус -> cancelled) или обновить статус.

        Args:
            request: HTTP запрос
            *args: Позиционные аргументы
            **kwargs: Именованные аргументы

        Returns:
            Response с обновленным заказом
        """
        partial = kwargs.pop("partial", False)
        instance = self.get_object()

        # Разрешаем изменение только статуса
        if "status" in request.data:
            new_status = request.data["status"]
            # Проверяем правила изменения статуса
            if instance.status == Order.STATUS_CANCELLED:
                from rest_framework.exceptions import ValidationError
                raise ValidationError({"status": "Нельзя изменить статус отмененного заказа."})
            
            if instance.status == Order.STATUS_DELIVERED:
                from rest_framework.exceptions import ValidationError
                raise ValidationError({"status": "Нельзя изменить статус доставленного заказа."})
            
            # Пользователь может отменить только pending заказ
            if new_status == Order.STATUS_CANCELLED and instance.status != Order.STATUS_PENDING:
                from rest_framework.exceptions import ValidationError
                raise ValidationError({"status": "Можно отменить только заказ со статусом 'pending'."})
            
            instance.status = new_status
            instance.save(update_fields=["status"])
            serializer = self.get_serializer(instance)
            return Response(serializer.data)
        
        # Для других полей используем стандартное обновление
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        return Response(serializer.data)

    def destroy(self, request, *args, **kwargs):
        """
        Отменяет заказ (DELETE).

        Фактически не удаляет заказ, а меняет статус на 'cancelled'.
        Можно отменить только заказ со статусом 'pending'.

        Args:
            request: HTTP запрос
            *args: Позиционные аргументы
            **kwargs: Именованные аргументы

        Returns:
            Response со статусом 204 No Content
        """
        instance = self.get_object()
        
        if instance.status != Order.STATUS_PENDING:
            from rest_framework.exceptions import ValidationError
            raise ValidationError({"detail": "Можно отменить только заказ со статусом 'pending'."})
        
        instance.status = Order.STATUS_CANCELLED
        instance.save(update_fields=["status"])
        
        return Response(status=status.HTTP_204_NO_CONTENT)


class CheckoutView(View):
    """
    Представление для оформления заказа.

    GET: Отображает форму оформления заказа с содержимым корзины.
    POST: Создает заказ из корзины, очищает корзину и перенаправляет на главную.
    """

    template_name = "checkout.html"

    def get(self, request):
        """
        Отображает страницу оформления заказа.

        Args:
            request: HTTP запрос

        Returns:
            HttpResponse с формой и содержимым корзины
        """
        cart = Cart(request)
        context = {
            "form": CheckoutForm(),
            "cart_items": list(cart.items()),
            "cart_total": cart.total(),
        }
        return render(request, self.template_name, context)

    def post(self, request):
        """
        Обрабатывает создание заказа из корзины.

        Требует аутентификации. Валидирует форму и корзину.
        Создает заказ и позиции заказа, пересчитывает итоговую стоимость.

        Args:
            request: HTTP запрос с данными формы

        Returns:
            HttpResponse с редиректом на главную или форму с ошибками
        """
        if not request.user.is_authenticated:
            return redirect("login")

        cart = Cart(request)
        form = CheckoutForm(request.POST)
        if not form.is_valid():
            return render(
                request,
                self.template_name,
                {"form": form, "cart_items": list(cart.items()), "cart_total": cart.total()},
            )

        if not cart.data:
            messages.error(request, "Cart is empty.")
            return redirect("home")

        # Проверяем наличие товаров на складе
        for item in cart.items():
            if item["quantity"] > item["product"].stock:
                messages.error(request, f"Not enough stock for {item['product'].name}. Available: {item['product'].stock}")
                return redirect("cart")

        address = f"{form.cleaned_data['full_name']}, {form.cleaned_data['phone']}, {form.cleaned_data['city']}, {form.cleaned_data['address']}"
        
        # Используем транзакцию для атомарности операции
        with transaction.atomic():
            order = Order.objects.create(
                user=request.user,
                shipping_address=address,
                status=Order.STATUS_PENDING,
            )

            for item in cart.items():
                OrderItem.objects.create(
                    order=order,
                    product=item["product"],
                    quantity=item["quantity"],
                    price=item["product"].price,
                )
                # Уменьшаем остаток на складе
                item["product"].stock -= item["quantity"]
                item["product"].save()

            order.recalc_total()
        
        cart.clear()
        
        # Отправляем email уведомления
        send_order_confirmation_email(order)
        send_order_notification_to_admin(order)
        
        messages.success(request, f"Order #{order.id} created.")
        return redirect("home")

