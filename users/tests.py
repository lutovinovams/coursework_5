from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from users.models import User


class UserTestCase(APITestCase):
    def test_user_registration(self):
        url = reverse('users:register')
        data = {
            'email': 'testuser@example.com',
            'password': 'StrongPassword123!',
            'tg_chat_id': '123456789',
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(User.objects.count(), 1)
        self.assertEqual(User.objects.get().email, 'testuser@example.com')

    def test_user_login(self):
        user = User.objects.create(email='login@example.com')
        user.set_password('StrongPassword123!')
        user.save()

        url = reverse('users:login')
        response = self.client.post(url, {'email': 'login@example.com', 'password': 'StrongPassword123!'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)
