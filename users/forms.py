"""Формы для пользователей."""
from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm

User = get_user_model()


class RegisterForm(UserCreationForm):
    """
    Форма регистрации нового пользователя.

    Расширяет стандартную форму UserCreationForm.
    """

    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={"class": "Input", "placeholder": "Email"})
    )

    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2")
        widgets = {
            "username": forms.TextInput(attrs={"class": "Input", "placeholder": "Username"}),
        }

    def __init__(self, *args, **kwargs):
        """Инициализирует форму с кастомными виджетами."""
        super().__init__(*args, **kwargs)
        self.fields["password1"].widget.attrs.update({"class": "Input", "placeholder": "Password"})
        self.fields["password2"].widget.attrs.update({"class": "Input", "placeholder": "Confirm Password"})

    def save(self, commit=True):
        """
        Сохраняет пользователя с email.

        Args:
            commit: Если True, сохраняет пользователя в БД

        Returns:
            User: Созданный пользователь
        """
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        if commit:
            user.save()
        return user


class ProfileEditForm(forms.ModelForm):
    """
    Форма редактирования профиля пользователя.

    Позволяет изменить email и username.
    """

    class Meta:
        model = User
        fields = ("username", "email", "first_name", "last_name")
        widgets = {
            "username": forms.TextInput(attrs={"class": "form-control"}),
            "email": forms.EmailInput(attrs={"class": "form-control"}),
            "first_name": forms.TextInput(attrs={"class": "form-control"}),
            "last_name": forms.TextInput(attrs={"class": "form-control"}),
        }


class PasswordChangeForm(forms.Form):
    """
    Форма смены пароля.

    Требует ввода старого пароля и нового пароля (с подтверждением).
    """

    old_password = forms.CharField(
        widget=forms.PasswordInput(attrs={"class": "form-control"}),
        label="Старый пароль"
    )
    new_password1 = forms.CharField(
        widget=forms.PasswordInput(attrs={"class": "form-control"}),
        label="Новый пароль"
    )
    new_password2 = forms.CharField(
        widget=forms.PasswordInput(attrs={"class": "form-control"}),
        label="Подтверждение нового пароля"
    )

    def __init__(self, user, *args, **kwargs):
        """
        Инициализирует форму с пользователем.

        Args:
            user: Пользователь, для которого меняется пароль
        """
        self.user = user
        super().__init__(*args, **kwargs)

    def clean_old_password(self):
        """
        Проверяет правильность старого пароля.

        Returns:
            str: Старый пароль

        Raises:
            forms.ValidationError: Если старый пароль неверный
        """
        old_password = self.cleaned_data.get("old_password")
        if not self.user.check_password(old_password):
            raise forms.ValidationError("Неверный старый пароль.")
        return old_password

    def clean_new_password2(self):
        """
        Проверяет совпадение нового пароля и подтверждения.

        Returns:
            str: Новый пароль

        Raises:
            forms.ValidationError: Если пароли не совпадают
        """
        password1 = self.cleaned_data.get("new_password1")
        password2 = self.cleaned_data.get("new_password2")
        if password1 and password2 and password1 != password2:
            raise forms.ValidationError("Пароли не совпадают.")
        return password2

    def save(self, commit=True):
        """
        Сохраняет новый пароль пользователя.

        Args:
            commit: Если True, сохраняет изменения

        Returns:
            User: Пользователь с новым паролем
        """
        password = self.cleaned_data["new_password1"]
        self.user.set_password(password)
        if commit:
            self.user.save()
        return self.user

