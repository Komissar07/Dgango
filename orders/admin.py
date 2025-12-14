from django.contrib import admin
from django.db.models import Count, Sum, Avg, Q
from django.utils.html import format_html
from .models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ("product", "quantity", "price")


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "status", "total_price", "created_at", "items_count")
    list_filter = ("status", "created_at")
    search_fields = ("user__username", "user__email", "id")
    readonly_fields = ("created_at", "updated_at", "analytics")
    inlines = [OrderItemInline]

    def items_count(self, obj):
        """Количество позиций в заказе."""
        return obj.items.count()
    items_count.short_description = "Позиций"

    def get_queryset(self, request):
        """Оптимизация запросов с аннотациями."""
        qs = super().get_queryset(request)
        return qs.select_related("user").prefetch_related("items").annotate(
            items_count=Count("items")
        )

    def analytics(self, obj):
        """Отображает аналитику по заказам."""
        # Общая выручка
        total_revenue = Order.objects.filter(
            status__in=["paid", "shipped", "delivered"]
        ).aggregate(
            total=Sum("total_price")
        )["total"] or 0

        # Количество заказов
        total_orders = Order.objects.count()
        completed_orders = Order.objects.filter(
            status__in=["paid", "shipped", "delivered"]
        ).count()

        # Средний чек
        avg_order = Order.objects.filter(
            status__in=["paid", "shipped", "delivered"]
        ).aggregate(
            avg=Avg("total_price")
        )["avg"] or 0

        # Заказы по статусам
        status_counts = Order.objects.values("status").annotate(
            count=Count("id")
        )

        html = f"""
        <div style="padding: 10px; background: #f9f9f9; border-radius: 5px;">
            <h3>Общая аналитика</h3>
            <p><strong>Общая выручка:</strong> {total_revenue:.2f} ₽</p>
            <p><strong>Всего заказов:</strong> {total_orders}</p>
            <p><strong>Завершенных заказов:</strong> {completed_orders}</p>
            <p><strong>Средний чек:</strong> {avg_order:.2f} ₽</p>
            <h4>Заказы по статусам:</h4>
            <ul>
        """
        for status_item in status_counts:
            html += f"<li>{status_item['status']}: {status_item['count']}</li>"
        html += "</ul></div>"
        return format_html(html)
    analytics.short_description = "Аналитика"

    fieldsets = (
        ("Основная информация", {
            "fields": ("user", "status", "total_price", "shipping_address")
        }),
        ("Даты", {
            "fields": ("created_at", "updated_at")
        }),
        ("Аналитика", {
            "fields": ("analytics",)
        }),
    )

    def changelist_view(self, request, extra_context=None):
        """Добавляет аналитику на страницу списка заказов."""
        extra_context = extra_context or {}
        
        # Общая выручка
        total_revenue = Order.objects.filter(
            status__in=["paid", "shipped", "delivered"]
        ).aggregate(
            total=Sum("total_price")
        )["total"] or 0

        # Количество заказов
        total_orders = Order.objects.count()
        
        # Средний чек
        avg_order = Order.objects.filter(
            status__in=["paid", "shipped", "delivered"]
        ).aggregate(
            avg=Avg("total_price")
        )["avg"] or 0

        extra_context["analytics"] = {
            "total_revenue": total_revenue,
            "total_orders": total_orders,
            "avg_order": avg_order,
        }
        
        return super().changelist_view(request, extra_context=extra_context)

