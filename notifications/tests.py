from datetime import date, datetime, time
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from django.utils import timezone

from habits.models import Habit
from notifications.models import ReminderLog

User = get_user_model()


class ReminderTest(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="reminderuser",
            password="TestPassword123!",
            telegram_chat_id="123456789",
        )

        self.habit = Habit.objects.create(
            user=self.user,
            place="Дом",
            time=time(9, 0),
            action="Учить Python",
            periodicity=1,
            start_date=date(2026, 11, 27),
            duration=120,
        )

        self.now = timezone.make_aware(
            datetime(2026, 11, 27, 9, 0, 20),
            timezone.get_current_timezone(),
        )

    @patch("notifications.management.commands.send_reminders." "send_telegram_message")
    def test_reminder_sent(self, mock_send):
        """Напоминание отправляется в нужное время."""

        with patch(
            "notifications.management.commands." "send_reminders.timezone.localtime",
            return_value=self.now,
        ):
            call_command("send_reminders")

        mock_send.assert_called_once()
        self.assertEqual(ReminderLog.objects.count(), 1)

    @patch("notifications.management.commands.send_reminders." "send_telegram_message")
    def test_no_duplicate_reminder(self, mock_send):
        """Одно напоминание нельзя отправить дважды."""

        with patch(
            "notifications.management.commands." "send_reminders.timezone.localtime",
            return_value=self.now,
        ):
            call_command("send_reminders")
            call_command("send_reminders")

        mock_send.assert_called_once()
        self.assertEqual(ReminderLog.objects.count(), 1)

    @patch("notifications.management.commands.send_reminders." "send_telegram_message")
    def test_periodicity(self, mock_send):
        """Напоминание учитывает периодичность."""

        self.habit.periodicity = 2
        self.habit.start_date = date(2026, 11, 26)
        self.habit.save()

        with patch(
            "notifications.management.commands." "send_reminders.timezone.localtime",
            return_value=self.now,
        ):
            call_command("send_reminders")

        mock_send.assert_not_called()

    @patch("notifications.management.commands.send_reminders." "send_telegram_message")
    def test_future_start_date(self, mock_send):
        """Напоминание не приходит до даты начала."""

        self.habit.start_date = date(2026, 11, 28)
        self.habit.save()

        with patch(
            "notifications.management.commands." "send_reminders.timezone.localtime",
            return_value=self.now,
        ):
            call_command("send_reminders")

        mock_send.assert_not_called()

    @patch("notifications.management.commands.send_reminders." "send_telegram_message")
    def test_no_telegram_chat_id(self, mock_send):
        """Без Chat ID уведомление не отправляется."""

        self.user.telegram_chat_id = None
        self.user.save()

        with patch(
            "notifications.management.commands." "send_reminders.timezone.localtime",
            return_value=self.now,
        ):
            call_command("send_reminders")

        mock_send.assert_not_called()
