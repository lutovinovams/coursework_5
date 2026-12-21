from datetime import time
from unittest.mock import patch
from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase
from habits.models import Habit
from habits.tasks import send_habit_reminders
from users.models import User


class HabitTestCase(APITestCase):
    def setUp(self):
        self.user = User.objects.create(email='owner@example.com', tg_chat_id='111222333')
        self.user.set_password('TestPass123!')
        self.user.save()

        self.other_user = User.objects.create(email='other@example.com')
        self.other_user.set_password('TestPass123!')
        self.other_user.save()

        self.client.force_authenticate(user=self.user)

        self.pleasant_habit = Habit.objects.create(
            user=self.user,
            place='Дом',
            time=time(20, 0),
            action='Принять ванну с пеной',
            is_pleasant=True,
            duration=60,
            periodicity=1,
        )

        self.habit = Habit.objects.create(
            user=self.user,
            place='Парк',
            time=time(19, 0),
            action='Прогулка вокруг квартала',
            is_pleasant=False,
            related_habit=self.pleasant_habit,
            duration=90,
            periodicity=1,
            is_public=True,
        )

    def test_create_habit_valid(self):
        url = reverse('habits:habit_create')
        data = {
            'place': 'Ресторан',
            'time': '18:30:00',
            'action': 'Не опаздывать на встречу',
            'reward': 'Заказать десерт',
            'duration': 60,
            'periodicity': 7,
            'is_public': False,
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Habit.objects.count(), 3)

    def test_validator_reward_and_related_habit_together(self):
        url = reverse('habits:habit_create')
        data = {
            'place': 'Дом',
            'time': '10:00:00',
            'action': 'Зарядка',
            'related_habit': self.pleasant_habit.id,
            'reward': 'Кофе',
            'duration': 60,
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_validator_duration_exceeds_120(self):
        url = reverse('habits:habit_create')
        data = {
            'place': 'Спортзал',
            'time': '10:00:00',
            'action': 'Тренировка',
            'duration': 150,
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_validator_related_habit_not_pleasant(self):
        url = reverse('habits:habit_create')
        data = {
            'place': 'Дом',
            'time': '10:00:00',
            'action': 'Чтение',
            'related_habit': self.habit.id,
            'duration': 60,
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_validator_pleasant_habit_with_reward(self):
        url = reverse('habits:habit_create')
        data = {
            'place': 'Дом',
            'time': '21:00:00',
            'action': 'Посмотреть сериал',
            'is_pleasant': True,
            'reward': 'Мороженое',
            'duration': 60,
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_validator_periodicity_invalid(self):
        url = reverse('habits:habit_create')
        data = {
            'place': 'Дом',
            'time': '10:00:00',
            'action': 'Уборка',
            'periodicity': 8,
            'duration': 60,
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_habit_list_pagination(self):
        for i in range(6):
            Habit.objects.create(
                user=self.user,
                place='Дом',
                time=time(12, 0),
                action=f'Привычка {i}',
                duration=30,
            )
        url = reverse('habits:habit_list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 5)
        self.assertIsNotNone(response.data['next'])

    def test_public_habit_list(self):
        self.client.force_authenticate(user=self.other_user)
        url = reverse('habits:public_habit_list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)

    def test_permissions_other_user_cannot_update_or_delete(self):
        self.client.force_authenticate(user=self.other_user)
        update_url = reverse('habits:habit_update', args=[self.habit.id])
        delete_url = reverse('habits:habit_delete', args=[self.habit.id])

        res_patch = self.client.patch(update_url, {'action': 'Взлом'})
        res_del = self.client.delete(delete_url)

        self.assertEqual(res_patch.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(res_del.status_code, status.HTTP_403_FORBIDDEN)

    def test_owner_update_and_delete(self):
        update_url = reverse('habits:habit_update', args=[self.habit.id])
        res_patch = self.client.patch(update_url, {'place': 'Сквер'})
        self.assertEqual(res_patch.status_code, status.HTTP_200_OK)
        self.habit.refresh_from_db()
        self.assertEqual(self.habit.place, 'Сквер')

        delete_url = reverse('habits:habit_delete', args=[self.habit.id])
        res_del = self.client.delete(delete_url)
        self.assertEqual(res_del.status_code, status.HTTP_204_NO_CONTENT)

    @patch('habits.tasks.send_telegram_message')
    def test_send_habit_reminders_task(self, mock_send):
        now = timezone.localtime()
        Habit.objects.create(
            user=self.user,
            place='Кухня',
            time=now.time().replace(second=0, microsecond=0),
            action='Выпить стакан воды',
            reward='Улыбнуться',
            duration=30,
            periodicity=1,
        )
        send_habit_reminders()
        mock_send.assert_called_once()
