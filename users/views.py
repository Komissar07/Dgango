"""Представления для пользователей (веб и API)."""
from django.contrib import messages
from django.contrib.auth import get_user_model, login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView, PasswordResetView
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.utils.decorators import method_decorator
from django.views import View
from django.views.generic.edit import FormView
from rest_framework import generics, permissions

from .forms import PasswordChangeForm, ProfileEditForm, RegisterForm
from .serializers import UserSerializer

import logging
from django.conf import settings

User = get_user_model()
logger = logging.getLogger(__name__)


class RegisterAPIView(generics.CreateAPIView):
    """
    API endpoint для регистрации нового пользователя.

    Доступен всем (AllowAny). Пароль хешируется автоматически при создании.
    """

    serializer_class = UserSerializer
    permission_classes = [permissions.AllowAny]


class ProfileAPIView(generics.RetrieveAPIView):
    """
    API endpoint для получения профиля текущего пользователя.

    Требует аутентификации. Возвращает данные текущего пользователя.
    """

    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        """
        Возвращает текущего аутентифицированного пользователя.

        Returns:
            User: Объект текущего пользователя
        """
        return self.request.user


class LoginPageView(LoginView):
    """
    Представление страницы входа (веб).

    Использует стандартную Django форму аутентификации.
    """

    template_name = "login.html"


class RegisterPageView(FormView):
    """Страница регистрации (FormView).

    Использует RegisterForm, сохраняет пользователя и логинит его.
    """
    template_name = "register.html"
    form_class = RegisterForm
    success_url = reverse_lazy("home")

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect("home")
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        user = form.save()
        login(self.request, user)
        messages.success(self.request, f"Добро пожаловать, {user.username}!")
        return super().form_valid(form)

    def form_invalid(self, form):
        logger.error('Register form invalid: %s', form.errors.as_json())
        for field, errs in form.errors.items():
            for e in errs:
                messages.error(self.request, f"{field}: {e}")
        return super().form_invalid(form)


class LogoutPageView(LogoutView):
    """
    Представление выхода из системы (веб).

    Для корректного перенаправления на главную после выхода указываем `next_page`.
    """

    # Перенаправлять на URL с именем 'home' после logout
    next_page = reverse_lazy('home')

    # Явно обрабатываем POST и GET — вызов logout и редирект на главную
    def post(self, request, *args, **kwargs):
        from django.contrib.auth import logout
        logger.warning('LogoutPageView POST called for user: %s', request.user)
        logout(request)
        logger.warning('User logged out; redirecting to home')
        # Создаём ответ-редирект и удаляем cookie сессии на клиенте — это надёжно завершит сессию в браузере
        response = redirect('home')
        response.delete_cookie(settings.SESSION_COOKIE_NAME)
        return response

    def get(self, request, *args, **kwargs):
        # Чтобы GET тоже перенаправлял (на случай, если форма делает GET или ссылка ведёт сюда)
        from django.contrib.auth import logout
        logger.warning('LogoutPageView GET called for user: %s', request.user)
        logout(request)
        logger.warning('User logged out (GET); redirecting to home')
        response = redirect('home')
        response.delete_cookie(settings.SESSION_COOKIE_NAME)
        return response


@method_decorator(login_required, name="dispatch")
class AccountPageView(View):
    """
    Представление личного кабинета (веб).

    Отображает историю заказов и информацию о профиле.
    Позволяет редактировать профиль и менять пароль.
    Доступно только аутентифицированным пользователям.
    """

    template_name = "account.html"

    def get(self, request):
        """
        Отображает личный кабинет с историей заказов.

        Args:
            request: HTTP запрос

        Returns:
            HttpResponse с личным кабинетом
        """
        orders = request.user.orders.all()

        # Фильтрация заказов по статусу
        status_filter = request.GET.get("status")
        if status_filter:
            orders = orders.filter(status=status_filter)

        # Сортировка заказов
        order_by = request.GET.get("order_by", "-created_at")
        orders = orders.order_by(order_by)

        context = {
            "orders": orders,
            "profile_form": ProfileEditForm(instance=request.user),
            "password_form": PasswordChangeForm(user=request.user),
            "status_filter": status_filter,
        }
        return render(request, self.template_name, context)

    def post(self, request):
        """
        Обрабатывает редактирование профиля или смену пароля.

        Args:
            request: HTTP запрос с данными формы

        Returns:
            HttpResponse с обновленным личным кабинетом
        """
        action = request.POST.get("action")

        if action == "edit_profile":
            form = ProfileEditForm(request.POST, instance=request.user)
            if form.is_valid():
                form.save()
                messages.success(request, "Профиль успешно обновлен.")
                return redirect("account")
            else:
                messages.error(request, "Ошибка при обновлении профиля.")
                context = {
                    "orders": request.user.orders.all(),
                    "profile_form": form,
                    "password_form": PasswordChangeForm(user=request.user),
                }
                return render(request, self.template_name, context)

        elif action == "change_password":
            form = PasswordChangeForm(user=request.user, data=request.POST)
            if form.is_valid():
                form.save()
                messages.success(request, "Пароль успешно изменен.")
                return redirect("account")
            else:
                messages.error(request, "Ошибка при смене пароля.")
                context = {
                    "orders": request.user.orders.all(),
                    "profile_form": ProfileEditForm(instance=request.user),
                    "password_form": form,
                }
                return render(request, self.template_name, context)

        return redirect("account")


class ForgotPasswordView(PasswordResetView):
    """
    Представление для сброса пароля (веб).

    Отображает форму для ввода email и отправляет письмо со ссылкой на сброс пароля.
    """

    template_name = "forgot_password.html"
    email_template_name = "registration/password_reset_email.html"
    success_url = reverse_lazy("password_reset_done")

    def form_valid(self, form):
        """
        Переопределяем form_valid чтобы явно передать domain_override с портом.
        Это гарантирует, что переменная {{ domain }} в шаблоне будет содержать порт.
        """
        # Получаем хост и добавляем порт 8000 для локальной разработки
        host = self.request.get_host()
        if ':' not in host:
            domain_with_port = f"{host}:8000"
        else:
            domain_with_port = host

        # Отправляем письмо с явно указанным domain
        form.save(
            domain_override=domain_with_port,
            use_https=self.request.is_secure(),
        )

        # Вызываем FormView.form_valid напрямую, чтобы избежать повторного вызова form.save()
        # в PasswordResetView.form_valid()
        return FormView.form_valid(self, form)
