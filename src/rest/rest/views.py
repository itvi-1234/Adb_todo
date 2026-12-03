"""HTTP layer for TODOs: checks the request, calls the repository, builds the response."""
import logging

from pymongo.errors import PyMongoError
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from .db import db
from .repositories import TodoRepository

logger = logging.getLogger(__name__)

MAX_DESCRIPTION_LENGTH = 255
DATABASE_ERROR_MESSAGE = "Could not reach the database. Please try again later."


def get_description(data):
    """Return the cleaned-up description from the request body, or raise ValueError."""
    description = data.get("description") if isinstance(data, dict) else None
    if not isinstance(description, str) or not description.strip():
        raise ValueError("'description' is required.")

    description = description.strip()
    if len(description) > MAX_DESCRIPTION_LENGTH:
        raise ValueError(
            f"'description' must be at most {MAX_DESCRIPTION_LENGTH} characters."
        )
    return description


class TodoListView(APIView):
    repository = TodoRepository(db["todos"])

    def get(self, request):
        try:
            todos = self.repository.list_all()
        except PyMongoError:
            logger.exception("Could not fetch todos")
            return Response(
                {"error": DATABASE_ERROR_MESSAGE},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )
        return Response(todos, status=status.HTTP_200_OK)

    def post(self, request):
        try:
            description = get_description(request.data)
        except ValueError as error:
            return Response({"error": str(error)}, status=status.HTTP_400_BAD_REQUEST)

        try:
            todo = self.repository.create(description)
        except PyMongoError:
            logger.exception("Could not create todo")
            return Response(
                {"error": DATABASE_ERROR_MESSAGE},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )
        return Response(todo, status=status.HTTP_201_CREATED)
