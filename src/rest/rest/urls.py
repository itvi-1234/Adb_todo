"""rest URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/3.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.urls import re_path

from .db import db
from .repositories import TodoRepository
from .views import TodoListView

# The concrete pieces are wired together here, in one place:
# the view gets the repository it should use, the repository gets its Mongo collection.
todo_repository = TodoRepository(db['todos'])

urlpatterns = [
    # Matches both /todos and /todos/ (a POST to /todos would otherwise fail on the
    # missing trailing slash, because Django can't redirect a POST).
    re_path(r'^todos/?$', TodoListView.as_view(repository=todo_repository), name='todos'),
]
