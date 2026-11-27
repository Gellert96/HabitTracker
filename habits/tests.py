from datetime import time

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase

from .models import Habit

User = get_user_model()


class HabitModelTest(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser", password="TestPassword123!"
        )

        self.habit = Habit(
            user=self.user,
            place="Дом",
            time=time(9, 0),
            action="Читать книгу",
            periodicity=1,
            duration=120,
        )

    def test_valid_habit(self):
        """Корректная привычка проходит валидацию."""
        self.habit.full_clean()

    def test_duration_more_than_120(self):
        """Привычка не должна длиться более 120 секунд."""
        self.habit.duration = 150

        with self.assertRaises(ValidationError):
            self.habit.full_clean()

    def test_periodicity_more_than_7(self):
        """Периодичность не должна превышать 7 дней."""
        self.habit.periodicity = 8

        with self.assertRaises(ValidationError):
            self.habit.full_clean()

    def test_periodicity_zero(self):
        """Периодичность не может быть нулевой."""
        self.habit.periodicity = 0

        with self.assertRaises(ValidationError):
            self.habit.full_clean()

    def test_reward_and_related_habit(self):
        """Нельзя указывать награду и связанную привычку."""
        pleasant_habit = Habit.objects.create(
            user=self.user,
            place="Дом",
            time=time(10, 0),
            action="Пить чай",
            is_pleasant=True,
            duration=60,
        )

        self.habit.reward = "Шоколадка"
        self.habit.related_habit = pleasant_habit

        with self.assertRaises(ValidationError):
            self.habit.full_clean()

    def test_pleasant_habit_with_reward(self):
        """У приятной привычки не должно быть награды."""
        self.habit.is_pleasant = True
        self.habit.reward = "Шоколадка"

        with self.assertRaises(ValidationError):
            self.habit.full_clean()
