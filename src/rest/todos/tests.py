from django.test import SimpleTestCase
from pymongo.errors import ServerSelectionTimeoutError
from rest_framework.test import APIClient, APIRequestFactory

from rest.db import db

from .repository import MongoTodoRepository, TodoRepository
from .views import MAX_LENGTH, TodoListView


class FakeRepository(TodoRepository):
    def __init__(self, todos=(), error=None):
        self.todos = list(todos)
        self.error = error

    def all(self):
        if self.error:
            raise self.error
        return list(self.todos)

    def add(self, description):
        if self.error:
            raise self.error
        todo = {"id": str(len(self.todos) + 1), "description": description}
        self.todos.append(todo)
        return todo


class TodoListViewTests(SimpleTestCase):
    def call(self, repository, method, body=None):
        request = getattr(APIRequestFactory(), method)("/todos", body, format="json")
        return TodoListView.as_view(repository=repository)(request)

    def test_get_returns_todos(self):
        todos = [{"id": "1", "description": "Learn Docker"}]

        response = self.call(FakeRepository(todos), "get")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data, todos)

    def test_post_saves_trimmed_description(self):
        repository = FakeRepository()

        response = self.call(repository, "post", {"description": "  Learn React  "})

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data, {"id": "1", "description": "Learn React"})
        self.assertEqual(repository.todos, [response.data])

    def test_post_accepts_max_length(self):
        response = self.call(FakeRepository(), "post", {"description": "a" * MAX_LENGTH})

        self.assertEqual(response.status_code, 201)

    def test_post_rejects_bad_description(self):
        bodies = [
            {},
            [],
            {"description": "   "},
            {"description": 123},
            {"description": "a" * (MAX_LENGTH + 1)},
        ]
        for body in bodies:
            with self.subTest(body=body):
                repository = FakeRepository()

                response = self.call(repository, "post", body)

                self.assertEqual(response.status_code, 400)
                self.assertIn("error", response.data)
                self.assertEqual(repository.todos, [])

    def test_database_error_returns_503(self):
        broken = FakeRepository(error=ServerSelectionTimeoutError("mongo is down"))

        with self.assertLogs("rest.errors", level="ERROR"):
            responses = [self.call(broken, "get"), self.call(broken, "post", {"description": "x"})]

        for response in responses:
            self.assertEqual(response.status_code, 503)
            self.assertIn("error", response.data)


class ApiTests(SimpleTestCase):
    """Requests that are answered before any database call."""

    def setUp(self):
        self.client = APIClient()

    def test_invalid_json_returns_400(self):
        response = self.client.post("/todos", "{oops", content_type="application/json")

        self.assertEqual(response.status_code, 400)
        self.assertIn("error", response.json())

    def test_form_post_is_rejected(self):
        # Only JSON is parsed, so a plain HTML form on another site can't post here
        # (a JSON request from another origin needs a CORS preflight, which is blocked).
        response = self.client.post("/todos", {"description": "x"}, format="multipart")

        self.assertEqual(response.status_code, 415)
        self.assertIn("error", response.json())

    def test_unsupported_method_returns_405(self):
        response = self.client.delete("/todos")

        self.assertEqual(response.status_code, 405)
        self.assertIn("error", response.json())

    def test_cors_allows_only_the_react_app(self):
        preflight = {"HTTP_ACCESS_CONTROL_REQUEST_METHOD": "POST"}

        allowed = self.client.options("/todos", HTTP_ORIGIN="http://localhost:3000", **preflight)
        blocked = self.client.options("/todos", HTTP_ORIGIN="http://evil.example", **preflight)

        self.assertEqual(
            allowed.headers.get("Access-Control-Allow-Origin"), "http://localhost:3000"
        )
        self.assertNotIn("Access-Control-Allow-Origin", blocked.headers)


class MongoTodoRepositoryTests(SimpleTestCase):
    """Runs against the real MongoDB container, in a separate collection."""

    def setUp(self):
        collection = db["todos_test"]
        collection.drop()
        self.addCleanup(collection.drop)
        self.repository = MongoTodoRepository(collection)

    def test_add_then_list_oldest_first(self):
        first = self.repository.add("Learn Docker")
        second = self.repository.add("Learn React")

        self.assertEqual(first["description"], "Learn Docker")
        self.assertIsInstance(first["id"], str)
        self.assertEqual(self.repository.all(), [first, second])
