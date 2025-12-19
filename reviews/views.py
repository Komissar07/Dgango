"""Представления для отзывов через REST API."""
from rest_framework import permissions, viewsets
from rest_framework.exceptions import ValidationError

from orders.models import OrderItem

from .models import Review
from .serializers import ReviewSerializer


class IsOwnerOrReadOnly(permissions.BasePermission):
    """
    Разрешение для проверки владельца объекта с возможностью чтения.

    Позволяет чтение всем, но изменение только владельцу отзыва.
    """

    def has_object_permission(self, request, view, obj):
        """
        Проверяет права доступа к объекту отзыва.

        Args:
            request: HTTP запрос
            view: ViewSet представление
            obj: Объект отзыва

        Returns:
            True если метод безопасный или пользователь владелец, иначе False
        """
        if request.method in permissions.SAFE_METHODS:
            return True
        return obj.user == request.user


class ReviewViewSet(viewsets.ModelViewSet):
    """
    ViewSet для управления отзывами через REST API.

    Поддерживает фильтрацию по товару через query параметр 'product'.
    Чтение доступно всем, создание/изменение только аутентифицированным пользователям.
    """

    serializer_class = ReviewSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, IsOwnerOrReadOnly]

    def get_queryset(self):
        """
        Возвращает queryset отзывов с опциональной фильтрацией по товару.

        Returns:
            QuerySet отзывов, отфильтрованный по product_id если указан
        """
        product_id = self.request.query_params.get("product")
        return Review.objects.filter(product_id=product_id) if product_id else Review.objects.all()

    def perform_create(self, serializer):
        """
        Сохраняет отзыв с автоматической установкой пользователя.
        Проверяет, что пользователь купил товар перед оставлением отзыва.

        Args:
            serializer: Сериализатор отзыва

        Raises:
            ValidationError: Если пользователь не покупал этот товар
        """
        product = serializer.validated_data["product"]
        user = self.request.user

        # Проверяем, есть ли у пользователя заказы с этим товаром
        has_purchased = OrderItem.objects.filter(
            order__user=user,
            product=product,
            order__status__in=["paid", "shipped", "delivered"]
        ).exists()

        if not has_purchased:
            raise ValidationError(
                {"detail": "Вы можете оставить отзыв только на товары, которые вы купили."}
            )

        serializer.save(user=user)
