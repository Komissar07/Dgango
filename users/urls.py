from django.contrib.auth import views as auth_views
from django.urls import path

from .views import (AccountPageView, ForgotPasswordView, LoginPageView,
                    LogoutPageView, RegisterPageView)

urlpatterns = [
    path("login/", LoginPageView.as_view(), name="login"),
    path("register/", RegisterPageView.as_view(), name="register"),
    path("logout/", LogoutPageView.as_view(), name="logout"),
    path("account/", AccountPageView.as_view(), name="account"),

    # Password reset flow
    path("forgot-password/", ForgotPasswordView.as_view(), name="forgot-password"),
    path("forgot-password/done/",
         auth_views.PasswordResetDoneView.as_view(template_name='registration/password_reset_done.html'),
         name='password_reset_done'),
    path("reset/<uidb64>/<token>/",
         auth_views.PasswordResetConfirmView.as_view(template_name='registration/password_reset_confirm.html'),
         name='password_reset_confirm'),
    path("reset/done/",
         auth_views.PasswordResetCompleteView.as_view(template_name='registration/password_reset_complete.html'),
         name='password_reset_complete'),
]
