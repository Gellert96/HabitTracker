from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework import status
from rest_framework.test import APIClient

User = get_user_model()


class UserAPITest(TestCase):

    def setUp(self):
        self.client = APIClient()

    def test_user_registration(self):
        """Пользователь может зарегистрироваться."""

        data = {
            "username": "newuser",
            "email": "newuser@example.com",
            "password": "TestPassword123!",
        }

        response = self.client.post(
            "/api/register/",
            data,
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED,
        )

        user = User.objects.get(username="newuser")

        self.assertTrue(user.check_password("TestPassword123!"))

        self.assertNotIn("password", response.data)

    def test_duplicate_username(self):
        """Нельзя зарегистрировать два одинаковых логина."""

        User.objects.create_user(
            username="existinguser",
            password="TestPassword123!",
        )

        response = self.client.post(
            "/api/register/",
            {
                "username": "existinguser",
                "email": "another@example.com",
                "password": "TestPassword123!",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

    def test_jwt_login(self):
        """Пользователь может получить JWT-токены."""

        User.objects.create_user(
            username="jwtuser",
            password="TestPassword123!",
        )

        response = self.client.post(
            "/api/token/",
            {
                "username": "jwtuser",
                "password": "TestPassword123!",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)

    def test_wrong_password(self):
        """Неверный пароль не даёт получить JWT-токен."""

        User.objects.create_user(
            username="jwtuser",
            password="TestPassword123!",
        )

        response = self.client.post(
            "/api/token/",
            {
                "username": "jwtuser",
                "password": "WrongPassword123!",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )

    def test_anonymous_user_cannot_access_habits(self):
        """Неавторизованный пользователь не видит привычки."""

        response = self.client.get("/api/habits/")

        self.assertIn(
            response.status_code,
            (
                status.HTTP_401_UNAUTHORIZED,
                status.HTTP_403_FORBIDDEN,
            ),
        )
