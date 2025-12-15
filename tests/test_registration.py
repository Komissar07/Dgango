from django.test import TestCase, Client
from django.contrib.auth import get_user_model


class RegistrationTest(TestCase):
    def test_register_creates_user(self):
        User = get_user_model()
        client = Client()
        resp = client.post('/users/register/', {
            'username': 'testreg',
            'email': 'testreg@example.com',
            'password1': 'RegPass12345',
            'password2': 'RegPass12345'
        }, follow=True)
        self.assertEqual(resp.status_code, 200)
        self.assertTrue(User.objects.filter(username='testreg').exists())

