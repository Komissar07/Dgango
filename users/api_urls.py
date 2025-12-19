from django.urls import include, path
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import (TokenObtainPairView,
                                            TokenRefreshView)

from .views import ProfileAPIView, RegisterAPIView

router = DefaultRouter()

urlpatterns = [
    path("users/register/", RegisterAPIView.as_view(), name="api-register"),
    path("users/profile/", ProfileAPIView.as_view(), name="api-profile"),
    path("users/login/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("users/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("", include(router.urls)),
]
