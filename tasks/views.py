from rest_framework import generics, permissions, viewsets

from .models import Task
from .serializers import RegisterSerializer, TaskSerializer


class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]


class TaskViewSet(viewsets.ModelViewSet):
    serializer_class = TaskSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ["status", "priority"]
    search_fields = ["title", "description"]
    ordering_fields = ["created_at", "updated_at", "due_date", "title"]

    def get_queryset(self):
        # Scope every read and detail operation to the signed-in user.
        # This also prevents one user from guessing another user's task ID.
        return Task.objects.filter(owner=self.request.user)

    def perform_create(self, serializer):
        # Never accept the owner from the request body.
        serializer.save(owner=self.request.user)
