from datetime import time

from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework import status
from rest_framework.test import APIClient

from .models import Habit

User = get_user_model()


class HabitAPITest(TestCase):

    def setUp(self):
        self.user1 = User.objects.create_user(
            username="user1",
            password="TestPassword123!",
        )

        self.user2 = User.objects.create_user(
            username="user2",
            password="TestPassword123!",
        )

        self.client = APIClient()
        self.client.force_authenticate(user=self.user1)

        self.habit = Habit.objects.create(
            user=self.user2,
            place="Дом",
            time=time(9, 0),
            action="Читать книгу",
            duration=120,
            periodicity=1,
            is_public=False,
        )

    def test_create_habit(self):
        """Пользователь может создать привычку."""

        data = {
            "place": "Парк",
            "time": "08:00:00",
            "action": "Зарядка",
            "duration": 120,
            "periodicity": 1,
            "is_pleasant": False,
        }

        response = self.client.post(
            "/api/habits/",
            data,
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED,
        )

        self.assertEqual(
            Habit.objects.get(id=response.data["id"]).user,
            self.user1,
        )

    def test_cannot_see_other_users_habit(self):
        """Пользователь не видит чужую приватную привычку."""

        response = self.client.get(f"/api/habits/{self.habit.id}/")

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND,
        )

    def test_cannot_delete_other_users_habit(self):
        """Пользователь не может удалить чужую привычку."""

        response = self.client.delete(f"/api/habits/{self.habit.id}/")

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND,
        )

        self.assertTrue(Habit.objects.filter(id=self.habit.id).exists())

    def test_public_habits(self):
        """Публичные привычки доступны авторизованным пользователям."""

        self.habit.is_public = True
        self.habit.save()

        response = self.client.get("/api/habits/public/")

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.assertIn("count", response.data)
        self.assertIn("results", response.data)

        self.assertTrue(
            any(habit["id"] == self.habit.id for habit in response.data["results"])
        )

    def test_invalid_duration(self):
        """API отклоняет привычку длительностью больше 120 секунд."""

        data = {
            "place": "Дом",
            "time": "10:00:00",
            "action": "Читать книгу",
            "duration": 150,
            "periodicity": 1,
        }

        response = self.client.post(
            "/api/habits/",
            data,
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

    def test_habit_pagination(self):
        """API возвращает не более 5 привычек на страницу."""

        for i in range(7):
            Habit.objects.create(
                user=self.user1,
                place="Дом",
                time=time(9, 0),
                action=f"Привычка {i}",
                duration=60,
                periodicity=1,
            )

        response = self.client.get("/api/habits/")

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.assertEqual(response.data["count"], 7)
        self.assertEqual(len(response.data["results"]), 5)
        self.assertIsNotNone(response.data["next"])

        second_page = self.client.get("/api/habits/?limit=5&offset=5")

        self.assertEqual(
            second_page.status_code,
            status.HTTP_200_OK,
        )
        self.assertEqual(
            len(second_page.data["results"]),
            2,
        )
