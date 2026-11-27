from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone


class Habit(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="habits"
    )

    place = models.CharField(max_length=255)
    time = models.TimeField()
    action = models.CharField(max_length=255)
    is_pleasant = models.BooleanField(default=False)

    related_habit = models.ForeignKey(
        "self", on_delete=models.SET_NULL, null=True, blank=True
    )

    periodicity = models.PositiveIntegerField(default=1)

    start_date = models.DateField(
        default=timezone.localdate,
        verbose_name="Дата начала привычки",
    )

    reward = models.CharField(max_length=255, blank=True, null=True)

    duration = models.PositiveIntegerField()
    is_public = models.BooleanField(default=False)

    def clean(self):
        super().clean()

        if self.reward and self.related_habit:
            raise ValidationError(
                "Нельзя одновременно указывать награду " "и связанную привычку."
            )

        if self.duration is not None and self.duration > 120:
            raise ValidationError(
                {"duration": ("Время выполнения не должно " "превышать 120 секунд.")}
            )

        if self.periodicity is not None:
            if not 1 <= self.periodicity <= 7:
                raise ValidationError(
                    {"periodicity": ("Периодичность должна быть " "от 1 до 7 дней.")}
                )

        if self.is_pleasant and (self.reward or self.related_habit):
            raise ValidationError(
                "У приятной привычки не может быть награды " "или связанной привычки."
            )

        if self.related_habit and not self.related_habit.is_pleasant:
            raise ValidationError(
                {"related_habit": ("Связанная привычка должна быть приятной.")}
            )

    def __str__(self):
        return self.action
