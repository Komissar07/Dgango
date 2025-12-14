from django.urls import path
from .views import LoginPageView, LogoutPageView, RegisterPageView, AccountPageView, ForgotPasswordView

urlpatterns = [
    path("login/", LoginPageView.as_view(), name="login"),
    path("register/", RegisterPageView.as_view(), name="register"),
    path("logout/", LogoutPageView.as_view(), name="logout"),
    path("account/", AccountPageView.as_view(), name="account"),
    path("forgot-password/", ForgotPasswordView.as_view(), name="forgot-password"),
]
