"""Tests for the /todos API. A fake repository stands in for MongoDB."""
from unittest.mock import patch

from django.test import SimpleTestCase
from pymongo.errors import ServerSelectionTimeoutError
from rest_framework.test import APIClient

from .views import MAX_DESCRIPTION_LENGTH, TodoListView


class FakeTodoRepository:
    """In-memory stand-in for TodoRepository."""

    def __init__(self, todos=None, error=None):
        self.todos = list(todos or [])
        self.error = error

    def list_all(self):
        if self.error:
            raise self.error
        return list(self.todos)

    def create(self, description):
        if self.error:
            raise self.error
        todo = {"id": str(len(self.todos) + 1), "description": description}
        self.todos.append(todo)
        return todo


class TodoListViewTests(SimpleTestCase):
    def setUp(self):
        self.client = APIClient()

    def use_repository(self, repository):
        patcher = patch.object(TodoListView, "repository", repository)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_get_returns_all_todos(self):
        todos = [{"id": "1", "description": "Learn Docker"}]
        self.use_repository(FakeTodoRepository(todos))

        response = self.client.get("/todos/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), todos)

    def test_post_creates_todo(self):
        repository = FakeTodoRepository()
        self.use_repository(repository)

        response = self.client.post(
            "/todos", {"description": "  Learn React  "}, format="json"
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json(), {"id": "1", "description": "Learn React"})
        self.assertEqual(len(repository.todos), 1)

    def test_post_without_description_returns_400(self):
        self.use_repository(FakeTodoRepository())

        for body in ({}, {"description": "   "}, {"description": 123}):
            with self.subTest(body=body):
                response = self.client.post("/todos/", body, format="json")
                self.assertEqual(response.status_code, 400)
                self.assertIn("error", response.json())

    def test_post_with_too_long_description_returns_400(self):
        self.use_repository(FakeTodoRepository())

        response = self.client.post(
            "/todos/",
            {"description": "a" * (MAX_DESCRIPTION_LENGTH + 1)},
            format="json",
        )

        self.assertEqual(response.status_code, 400)

    def test_database_error_returns_503(self):
        self.use_repository(
            FakeTodoRepository(error=ServerSelectionTimeoutError("mongo is down"))
        )

        with self.assertLogs("rest.views", level="ERROR"):
            get_response = self.client.get("/todos/")
            post_response = self.client.post(
                "/todos/", {"description": "Learn Mongo"}, format="json"
            )

        self.assertEqual(get_response.status_code, 503)
        self.assertEqual(post_response.status_code, 503)

    def test_only_the_react_app_is_allowed_by_cors(self):
        self.use_repository(FakeTodoRepository())

        allowed = self.client.get("/todos/", HTTP_ORIGIN="http://localhost:3000")
        blocked = self.client.get("/todos/", HTTP_ORIGIN="http://evil.example.com")

        self.assertEqual(
            allowed.headers.get("Access-Control-Allow-Origin"), "http://localhost:3000"
        )
        self.assertNotIn("Access-Control-Allow-Origin", blocked.headers)
