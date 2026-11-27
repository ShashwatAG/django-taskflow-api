from datetime import date

from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken

from .models import Task

User = get_user_model()


class TaskAPITests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="alice",
            email="alice@example.com",
            password="StrongPass123!",
        )
        self.other_user = User.objects.create_user(
            username="bob",
            email="bob@example.com",
            password="StrongPass123!",
        )
        self.task = Task.objects.create(
            owner=self.user,
            title="Prepare interview",
            description="Revise Django REST Framework",
            due_date=date(2026, 12, 5),
        )
        access_token = str(RefreshToken.for_user(self.user).access_token)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {access_token}")

    def test_authenticated_user_can_list_own_tasks(self):
        response = self.client.get("/api/tasks/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)

    def test_user_cannot_retrieve_another_users_task(self):
        other_task = Task.objects.create(owner=self.other_user, title="Private task")
        response = self.client.get(f"/api/tasks/{other_task.id}/")
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_user_can_create_task(self):
        response = self.client.post(
            "/api/tasks/",
            {
                "title": "Learn Django ORM",
                "description": "Practise QuerySets",
                "status": "pending",
                "priority": "high",
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        created_task = Task.objects.get(id=response.data["id"])
        self.assertEqual(created_task.owner, self.user)

    def test_title_cannot_be_blank(self):
        response = self.client.post(
            "/api/tasks/",
            {"title": "   "},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_anonymous_user_cannot_list_tasks(self):
        self.client.credentials()
        response = self.client.get("/api/tasks/")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_user_can_update_own_task(self):
        response = self.client.patch(
            f"/api/tasks/{self.task.id}/",
            {"status": "completed"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.task.refresh_from_db()
        self.assertEqual(self.task.status, Task.Status.COMPLETED)

    def test_user_can_delete_own_task(self):
        response = self.client.delete(f"/api/tasks/{self.task.id}/")
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Task.objects.filter(id=self.task.id).exists())

    def test_registration_creates_user_without_returning_password(self):
        response = self.client.post(
            "/api/auth/register/",
            {
                "username": "charlie",
                "email": "charlie@example.com",
                "password": "StrongPass456!",
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertNotIn("password", response.data)
        self.assertTrue(User.objects.filter(username="charlie").exists())
