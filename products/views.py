"""Представления для товаров и категорий (веб и API)."""
from django.views.generic import DetailView, ListView
from rest_framework import filters, viewsets, permissions
from rest_framework.decorators import action
from rest_framework.response import Response

from reviews.models import Review
from reviews.serializers import ReviewSerializer
from .models import Category, Product
from .serializers import CategorySerializer, ProductSerializer


class ProductListView(ListView):
    """
    Представление списка товаров с фильтрацией и сортировкой.

    Поддерживает:
    - Фильтрацию по категории (GET параметр 'category')
    - Поиск по названию (GET параметр 'q')
    - Сортировку: по цене (asc/desc), по дате создания (new)
    - Пагинацию (12 товаров на страницу)
    """

    model = Product
    template_name = "home.html"
    paginate_by = 12

    def get_queryset(self):
        """
        Возвращает отфильтрованный и отсортированный queryset товаров.

        Returns:
            QuerySet активных товаров с оптимизацией через select_related
        """
        queryset = Product.objects.filter(is_active=True).select_related("category")
        category_slug = self.request.GET.get("category")
        search = self.request.GET.get("q")
        order = self.request.GET.get("order", "new")
        if category_slug:
            queryset = queryset.filter(category__slug=category_slug)
        if search:
            queryset = queryset.filter(name__icontains=search)
        if order == "price_asc":
            queryset = queryset.order_by("price")
        elif order == "price_desc":
            queryset = queryset.order_by("-price")
        else:
            queryset = queryset.order_by("-created_at")
        return queryset

    def get_context_data(self, **kwargs):
        """
        Добавляет в контекст список категорий и текущие параметры фильтрации.

        Args:
            **kwargs: Дополнительные аргументы контекста

        Returns:
            dict: Контекст шаблона с категориями и параметрами фильтрации
        """
        context = super().get_context_data(**kwargs)
        context["categories"] = Category.objects.all()
        context["current_category"] = self.request.GET.get("category")
        context["current_order"] = self.request.GET.get("order", "new")
        return context


class ProductDetailView(DetailView):
    """
    Представление детальной страницы товара.

    Использует slug для получения товара из URL.
    """

    model = Product
    template_name = "product_detail.html"
    slug_field = "slug"
    slug_url_kwarg = "slug"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['reviews'] = self.object.reviews.all()
        return context


class CategoryViewSet(viewsets.ModelViewSet):
    """
    ViewSet для управления категориями через REST API.

    Доступен всем пользователям (AllowAny).
    Поддерживает стандартные CRUD операции.
    """

    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [permissions.AllowAny]


class ProductViewSet(viewsets.ModelViewSet):
    """
    ViewSet для управления товарами через REST API.

    Доступен всем пользователям (AllowAny).
    Поддерживает:
    - Поиск по названию и описанию
    - Сортировку по цене и дате создания
    - Стандартные CRUD операции
    - Получение отзывов по товару через /api/products/<id>/reviews/
    """

    queryset = Product.objects.select_related("category").all()
    serializer_class = ProductSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["name", "description"]
    ordering_fields = ["price", "created_at"]
    permission_classes = [permissions.AllowAny]

    @action(detail=True, methods=["get", "post"], url_path="reviews")
    def reviews(self, request, pk=None):
        """
        Получить список отзывов для товара или создать новый отзыв.

        GET /api/products/<id>/reviews/ - список отзывов
        POST /api/products/<id>/reviews/ - создать отзыв (требует аутентификации)
        """
        product = self.get_object()
        if request.method == "GET":
            reviews = Review.objects.filter(product=product)
            serializer = ReviewSerializer(reviews, many=True)
            return Response(serializer.data)
        elif request.method == "POST":
            if not request.user.is_authenticated:
                return Response(
                    {"detail": "Требуется аутентификация."},
                    status=403
                )
            # Импортируем здесь, чтобы избежать циклических импортов
            from orders.models import OrderItem
            from rest_framework.exceptions import ValidationError
            
            # Проверяем, что пользователь купил этот товар
            has_purchased = OrderItem.objects.filter(
                order__user=request.user,
                product=product,
                order__status__in=["paid", "shipped", "delivered"]
            ).exists()
            
            if not has_purchased:
                raise ValidationError(
                    {"detail": "Вы можете оставить отзыв только на товары, которые вы купили."}
                )
            
            serializer = ReviewSerializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            serializer.save(product=product, user=request.user)
            return Response(serializer.data, status=201)

