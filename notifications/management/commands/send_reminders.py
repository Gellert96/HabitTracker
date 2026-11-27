from datetime import datetime, timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from habits.models import Habit
from notifications.models import ReminderLog
from notifications.services import send_telegram_message


class Command(BaseCommand):
    help = "Отправляет напоминания о привычках в Telegram"

    def handle(self, *args, **options):
        now = timezone.localtime()
        today = now.date()

        habits = Habit.objects.select_related("user").all()

        for habit in habits:
            if not habit.user.telegram_chat_id:
                continue

            if habit.periodicity < 1 or habit.periodicity > 7:
                continue

            # Не отправляем до даты начала привычки
            if today < habit.start_date:
                continue

            # Проверяем периодичность
            days_passed = (today - habit.start_date).days

            if days_passed % habit.periodicity != 0:
                continue

            # Время напоминания на текущую дату
            scheduled = timezone.make_aware(
                datetime.combine(today, habit.time),
                timezone.get_current_timezone(),
            )

            # Отправляем в течение минуты после
            # запланированного времени
            if not (scheduled <= now < scheduled + timedelta(minutes=1)):
                continue

            # Не отправляем повторно
            if ReminderLog.objects.filter(
                habit=habit,
                scheduled_for=scheduled,
            ).exists():
                continue

            message = (
                "🔔 Напоминание от HabitTracker!\n\n"
                f"Привычка: {habit.action}\n"
                f"Место: {habit.place}\n"
                f"Время: {habit.time.strftime('%H:%M')}\n"
                f"Периодичность: каждые {habit.periodicity} дн."
            )

            try:
                send_telegram_message(
                    habit.user.telegram_chat_id,
                    message,
                )

                ReminderLog.objects.create(
                    user=habit.user,
                    habit=habit,
                    scheduled_for=scheduled,
                )

                self.stdout.write(self.style.SUCCESS(f"Отправлено: {habit.action}"))

            except Exception as error:
                self.stderr.write(f"Ошибка отправки '{habit.action}': {error}")
