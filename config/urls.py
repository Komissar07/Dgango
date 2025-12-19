"""
Главный файл URL конфигурации проекта.

Определяет маршруты для:
- Веб-интерфейса (Django views)
- REST API (DRF)
- Админ-панели
- Документации API (Swagger)
"""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from django.views.generic import TemplateView
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

from products.views import ProductListView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", ProductListView.as_view(), name="home"),
    path("products/", include("products.urls")),
    path("orders/", include("orders.urls")),
    path("users/", include("users.urls")),
    path("reviews/", include("reviews.urls")),
    path("cart/", include("cart.urls")),
    # Статическая страница guides-recipes
    path("guides-recipes/", TemplateView.as_view(template_name="guides-recipes.html"), name="guides_recipes"),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="api-docs"),
    path("api/", include("products.api_urls")),
    path("api/", include("orders.api_urls")),
    path("api/", include("users.api_urls")),
    path("api/", include("reviews.api_urls")),
    path("api/", include("cart.api_urls")),
]

# В режиме разработки отдадим медиа-файлы из MEDIA_ROOT
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    # Для локальной разработки: отдаём статику из STATIC_ROOT
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
