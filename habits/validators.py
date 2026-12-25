from rest_framework.serializers import ValidationError


class RewardOrRelatedHabitValidator:
    """Исключает одновременный выбор связанной привычки и указания вознаграждения."""

    def __call__(self, value):
        related_habit = value.get('related_habit')
        reward = value.get('reward')
        if related_habit and reward:
            raise ValidationError(
                'Нельзя одновременно выбрать связанную привычку и указать вознаграждение.'
            )


class DurationValidator:
    """Время выполнения должно быть не больше 120 секунд."""

    def __call__(self, value):
        duration = value.get('duration')
        if duration is not None and duration > 120:
            raise ValidationError('Время выполнения привычки не может превышать 120 секунд.')


class RelatedHabitIsPleasantValidator:
    """В связанные привычки могут попадать только привычки с признаком приятной привычки."""

    def __call__(self, value):
        related_habit = value.get('related_habit')
        if related_habit and not related_habit.is_pleasant:
            raise ValidationError('Связанной привычкой может быть только приятная привычка.')


class PleasantHabitValidator:
    """У приятной привычки не может быть вознаграждения или связанной привычки."""

    def __call__(self, value):
        is_pleasant = value.get('is_pleasant')
        related_habit = value.get('related_habit')
        reward = value.get('reward')
        if is_pleasant and (related_habit or reward):
            raise ValidationError(
                'У приятной привычки не может быть вознаграждения или связанной привычки.'
            )


class PeriodicityValidator:
    """Нельзя выполнять привычку реже, чем 1 раз в 7 дней (и чаще 1 раза в день)."""

    def __call__(self, value):
        periodicity = value.get('periodicity')
        if periodicity is not None and (periodicity < 1 or periodicity > 7):
            raise ValidationError('Периодичность выполнения привычки должна быть от 1 до 7 дней.')
