from celery import shared_task
from django.utils import timezone
from habits.models import Habit
from habits.services import send_telegram_message


@shared_task
def send_habit_reminders():
    """Проверяет привычки и отправляет напоминания в Telegram."""
    now = timezone.localtime()
    current_time = now.time()
    today = now.date()

    habits = Habit.objects.filter(
        is_pleasant=False,
        user__tg_chat_id__isnull=False,
        time__hour=current_time.hour,
        time__minute=current_time.minute,
    ).select_related('user', 'related_habit')

    for habit in habits:
        if habit.last_reminder:
            days_passed = (today - habit.last_reminder).days
            if days_passed < habit.periodicity:
                continue

        message = (
            f'Напоминание о привычке!\n'
            f'Действие: {habit.action}\n'
            f'Время: {habit.time.strftime("%H:%M")}\n'
            f'Место: {habit.place}\n'
            f'Время на выполнение: {habit.duration} сек.'
        )
        if habit.reward:
            message += f'\nВознаграждение: {habit.reward}'
        elif habit.related_habit:
            message += f'\nПриятная привычка после: {habit.related_habit.action}'

        send_telegram_message(habit.user.tg_chat_id, message)
        habit.last_reminder = today
        habit.save(update_fields=['last_reminder'])
