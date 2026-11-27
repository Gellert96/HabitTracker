from django.conf import settings
from django.db import models


class ReminderLog(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
    )

    habit = models.ForeignKey(
        "habits.Habit",
        on_delete=models.CASCADE,
    )

    scheduled_for = models.DateTimeField()

    sent_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["habit", "scheduled_for"],
                name="unique_habit_reminder",
            )
        ]

    def __str__(self):
        return f"{self.habit.action} — {self.sent_at}"
