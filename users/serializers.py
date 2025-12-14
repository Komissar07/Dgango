"""Сериализаторы для пользователей."""
from django.contrib.auth import get_user_model
from rest_framework import serializers

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    """
    Сериализатор для модели User.

    Пароль доступен только для записи (write_only) и хешируется при создании.
    """

    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ["id", "username", "email", "password"]

    def create(self, validated_data):
        """
        Создает пользователя с хешированным паролем.

        Args:
            validated_data: Валидированные данные пользователя

        Returns:
            User: Созданный объект пользователя
        """
        password = validated_data.pop("password")
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user

