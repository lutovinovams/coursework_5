from django.conf import settings
from django.db import models

NULLABLE = {'blank': True, 'null': True}


class Habit(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='habits',
        verbose_name='Создатель привычки',
        **NULLABLE,
    )
    place = models.CharField(max_length=255, verbose_name='Место')
    time = models.TimeField(verbose_name='Время выполнения')
    action = models.CharField(max_length=255, verbose_name='Действие')
    is_pleasant = models.BooleanField(default=False, verbose_name='Признак приятной привычки')
    related_habit = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        verbose_name='Связанная привычка',
        **NULLABLE,
    )
    periodicity = models.PositiveSmallIntegerField(default=1, verbose_name='Периодичность (в днях)')
    reward = models.CharField(max_length=255, verbose_name='Вознаграждение', **NULLABLE)
    duration = models.PositiveSmallIntegerField(verbose_name='Время на выполнение (в секундах)')
    is_public = models.BooleanField(default=False, verbose_name='Признак публичности')
    last_reminder = models.DateField(verbose_name='Дата последнего напоминания', **NULLABLE)

    class Meta:
        verbose_name = 'Привычка'
        verbose_name_plural = 'Привычки'
        ordering = ('id',)

    def __str__(self):
        return f'Я буду {self.action} в {self.time} в {self.place}'
