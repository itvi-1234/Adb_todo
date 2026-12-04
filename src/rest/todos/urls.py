from django.urls import re_path

from rest.db import db

from .repository import MongoTodoRepository
from .views import TodoListView

todos = MongoTodoRepository(db["todos"])

urlpatterns = [
    # With or without the trailing slash: Django can't redirect a POST to add it.
    re_path(r"^todos/?$", TodoListView.as_view(repository=todos), name="todos"),
]
