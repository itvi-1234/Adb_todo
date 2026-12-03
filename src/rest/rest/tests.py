"""Tests for the /todos API. A fake repository stands in for MongoDB."""
from django.test import SimpleTestCase
from django.urls import resolve
from pymongo.errors import ServerSelectionTimeoutError
from rest_framework.test import APIClient, APIRequestFactory

from .views import MAX_DESCRIPTION_LENGTH, TodoListView


class FakeTodoRepository:
    """In-memory stand-in for TodoRepository (same two methods)."""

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
    """The view gets a fake repository injected, exactly like urls.py injects the real one."""

    def setUp(self):
        self.factory = APIRequestFactory()

    def call(self, repository, method, data=None):
        view = TodoListView.as_view(repository=repository)
        request = getattr(self.factory, method)("/todos", data, format="json")
        response = view(request)
        response.render()
        return response

    def test_get_returns_all_todos(self):
        todos = [{"id": "1", "description": "Learn Docker"}]

        response = self.call(FakeTodoRepository(todos), "get")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data, todos)

    def test_post_creates_todo(self):
        repository = FakeTodoRepository()

        response = self.call(repository, "post", {"description": "  Learn React  "})

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data, {"id": "1", "description": "Learn React"})
        self.assertEqual(len(repository.todos), 1)

    def test_post_without_description_returns_400(self):
        for body in ({}, {"description": "   "}, {"description": 123}):
            with self.subTest(body=body):
                response = self.call(FakeTodoRepository(), "post", body)
                self.assertEqual(response.status_code, 400)
                self.assertIn("error", response.data)

    def test_post_with_too_long_description_returns_400(self):
        body = {"description": "a" * (MAX_DESCRIPTION_LENGTH + 1)}

        response = self.call(FakeTodoRepository(), "post", body)

        self.assertEqual(response.status_code, 400)

    def test_database_error_returns_503(self):
        broken = FakeTodoRepository(error=ServerSelectionTimeoutError("mongo is down"))

        with self.assertLogs("rest.views", level="ERROR"):
            get_response = self.call(broken, "get")
            post_response = self.call(broken, "post", {"description": "Learn Mongo"})

        self.assertEqual(get_response.status_code, 503)
        self.assertEqual(post_response.status_code, 503)


class RoutingAndCorsTests(SimpleTestCase):
    def test_todos_url_works_with_and_without_slash(self):
        for url in ("/todos", "/todos/"):
            with self.subTest(url=url):
                self.assertIs(resolve(url).func.view_class, TodoListView)

    def test_only_the_react_app_is_allowed_by_cors(self):
        # A CORS preflight is answered by the middleware, so no database is needed.
        client = APIClient()
        preflight = {"HTTP_ACCESS_CONTROL_REQUEST_METHOD": "POST"}

        allowed = client.options("/todos/", HTTP_ORIGIN="http://localhost:3000", **preflight)
        blocked = client.options("/todos/", HTTP_ORIGIN="http://evil.example.com", **preflight)

        self.assertEqual(
            allowed.headers.get("Access-Control-Allow-Origin"), "http://localhost:3000"
        )
        self.assertNotIn("Access-Control-Allow-Origin", blocked.headers)
