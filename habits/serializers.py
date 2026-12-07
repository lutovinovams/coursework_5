from rest_framework import serializers
from habits.models import Habit
from habits.validators import (
    DurationValidator,
    PeriodicityValidator,
    PleasantHabitValidator,
    RelatedHabitIsPleasantValidator,
    RewardOrRelatedHabitValidator,
)


class HabitSerializer(serializers.ModelSerializer):
    class Meta:
        model = Habit
        fields = '__all__'
        read_only_fields = ('user',)

    def validate(self, attrs):
        # При PATCH объединяем существующие поля экземпляра с новыми данными
        instance_data = {}
        if self.instance:
            instance_data = {
                'is_pleasant': self.instance.is_pleasant,
                'related_habit': self.instance.related_habit,
                'reward': self.instance.reward,
                'duration': self.instance.duration,
                'periodicity': self.instance.periodicity,
            }
        data = {**instance_data, **attrs}

        validators = [
            RewardOrRelatedHabitValidator(),
            DurationValidator(),
            RelatedHabitIsPleasantValidator(),
            PleasantHabitValidator(),
            PeriodicityValidator(),
        ]
        for validator in validators:
            validator(data)

        return attrs
