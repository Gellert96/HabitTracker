from celery import shared_task
from django.core.management import call_command


@shared_task
def send_habit_reminders():
    """Проверяет расписание и отправляет напоминания."""
    call_command("send_reminders")
