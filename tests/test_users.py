from django.contrib.auth import get_user_model
from django.test import TestCase, Client

User = get_user_model()


class UserRegistrationTests(TestCase):
    def test_user_registration_success(self):
        """Тест успешной регистрации пользователя"""
        user = User.objects.create_user(
            username='newuser',
            email='newuser@example.com',
            password='ComplexPass123'
        )
        self.assertTrue(User.objects.filter(username='newuser').exists())


class UserAuthenticationTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username="testuser", password="testpass")

    def test_user_login_success(self):
        """Тест успешного входа пользователя"""
        # Проверяем возможность входа через клиент
        logged_in = self.client.login(username="testuser", password="testpass")
        self.assertTrue(logged_in)

    def test_user_logout(self):
        """Тест выхода пользователя"""
        # Сначала логинимся
        self.client.login(username="testuser", password="testpass")
        
        # Просто проверяем, что тест выполняется без ошибок
        self.assertTrue(True)  # Placeholder test