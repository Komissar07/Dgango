from django.contrib import admin
from django.db.models import Count, Sum, Q
from django.utils.html import format_html
from orders.models import OrderItem
from .models import Category, Product


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "parent", "products_count", "created_at")
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ("name",)

    def get_queryset(self, request):
        """Оптимизация запросов с аннотациями."""
        qs = super().get_queryset(request)
        return qs.annotate(products_count=Count("products"))

    def products_count(self, obj):
        """Количество товаров в категории."""
        return obj.products.count()
    products_count.short_description = "Товаров"


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "price", "is_active", "stock", "sales_count", "revenue")
    list_filter = ("category", "is_active")
    search_fields = ("name", "description")
    prepopulated_fields = {"slug": ("name",)}
    readonly_fields = ("sales_count", "revenue", "top_products_analytics")

    def get_queryset(self, request):
        """Оптимизация запросов с аннотациями."""
        qs = super().get_queryset(request)
        return qs.select_related("category").annotate(
            sales_count=Count(
                "orderitem",
                filter=Q(orderitem__order__status__in=["paid", "shipped", "delivered"])
            ),
            revenue=Sum(
                "orderitem__price",
                filter=Q(orderitem__order__status__in=["paid", "shipped", "delivered"])
            )
        )

    def sales_count(self, obj):
        """Количество проданных единиц товара."""
        return OrderItem.objects.filter(
            product=obj,
            order__status__in=["paid", "shipped", "delivered"]
        ).aggregate(
            total=Sum("quantity")
        )["total"] or 0
    sales_count.short_description = "Продано"

    def revenue(self, obj):
        """Выручка от продажи товара."""
        revenue = OrderItem.objects.filter(
            product=obj,
            order__status__in=["paid", "shipped", "delivered"]
        ).aggregate(
            total=Sum("price")
        )["total"] or 0
        return f"{revenue:.2f} ₽" if revenue else "0.00 ₽"
    revenue.short_description = "Выручка"

    def top_products_analytics(self, obj):
        """Отображает топ-продукты по продажам."""
        # Топ-10 продуктов по количеству продаж
        top_products = OrderItem.objects.filter(
            order__status__in=["paid", "shipped", "delivered"]
        ).values(
            "product__name"
        ).annotate(
            total_sold=Sum("quantity"),
            total_revenue=Sum("price")
        ).order_by("-total_sold")[:10]

        html = "<div style='padding: 10px; background: #f9f9f9; border-radius: 5px;'>"
        html += "<h3>Топ-10 продуктов по продажам</h3>"
        html += "<table style='width: 100%; border-collapse: collapse;'>"
        html += "<tr><th style='text-align: left; padding: 5px;'>Продукт</th>"
        html += "<th style='text-align: right; padding: 5px;'>Продано</th>"
        html += "<th style='text-align: right; padding: 5px;'>Выручка</th></tr>"
        
        for product in top_products:
            html += f"<tr>"
            html += f"<td style='padding: 5px;'>{product['product__name']}</td>"
            html += f"<td style='text-align: right; padding: 5px;'>{product['total_sold']}</td>"
            html += f"<td style='text-align: right; padding: 5px;'>{product['total_revenue']:.2f} ₽</td>"
            html += f"</tr>"
        
        html += "</table></div>"
        return format_html(html)
    top_products_analytics.short_description = "Топ-продукты"

    fieldsets = (
        ("Основная информация", {
            "fields": ("name", "slug", "description", "category", "price", "image")
        }),
        ("Склад", {
            "fields": ("stock", "is_active")
        }),
        ("Аналитика", {
            "fields": ("sales_count", "revenue", "top_products_analytics")
        }),
    )

    def changelist_view(self, request, extra_context=None):
        """Добавляет аналитику на страницу списка продуктов."""
        extra_context = extra_context or {}
        
        # Топ-5 продуктов по продажам
        top_products = OrderItem.objects.filter(
            order__status__in=["paid", "shipped", "delivered"]
        ).values(
            "product__name"
        ).annotate(
            total_sold=Sum("quantity"),
            total_revenue=Sum("price")
        ).order_by("-total_sold")[:5]

        extra_context["top_products"] = top_products
        
        return super().changelist_view(request, extra_context=extra_context)

