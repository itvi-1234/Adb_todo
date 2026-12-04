from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from .repository import TodoRepository

MAX_LENGTH = 255


def clean_description(data):
    """Return the trimmed description from the request body, or raise ValueError."""
    value = data.get("description") if isinstance(data, dict) else None
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Description must be a non-empty string.")

    value = value.strip()
    if len(value) > MAX_LENGTH:
        raise ValueError(f"Description must be at most {MAX_LENGTH} characters.")
    return value


class TodoListView(APIView):
    repository: TodoRepository = None  # passed in by urls.py

    def get(self, request):
        return Response(self.repository.all())

    def post(self, request):
        try:
            description = clean_description(request.data)
        except ValueError as error:
            return Response({"error": str(error)}, status=status.HTTP_400_BAD_REQUEST)

        todo = self.repository.add(description)
        return Response(todo, status=status.HTTP_201_CREATED)
