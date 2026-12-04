[![Architecture diagram](docs/architecture.png)](https://itvi-1234.github.io/Adb_todo/architecture.html)

**[Open the interactive diagram](https://itvi-1234.github.io/Adb_todo/architecture.html)**: press play to watch a request move through the app, or click any part to see what it does.

# TODO App

A small TODO app. You type a TODO, it is saved in MongoDB, and the list on the page updates.

- **Frontend:** React 19 (hooks only) + Vite, on http://localhost:3000
- **Backend:** Django 6.1 + Django REST framework, on http://localhost:8000
- **Database:** MongoDB 9.0, on port 27017
- Everything runs in **Docker**: three containers started by `docker compose`.

## How to run it

You only need Docker installed.

1. Clone the repo and go into it:
   ```bash
   git clone https://github.com/itvi-1234/Adb_todo.git
   cd Adb_todo
   ```
2. Tell Docker where the code is (do this in every new terminal):
   ```bash
   export ADBREW_CODEBASE_PATH="$(pwd)/src"
   ```
3. Build and start the containers:
   ```bash
   docker compose build
   docker compose up -d
   ```
4. Check that all three are running:
   ```bash
   docker ps
   ```
   You should see `app`, `api` and `mongo`. The api waits until MongoDB is healthy before it starts.
5. Open http://localhost:3000. The first start takes a minute, because `npm ci` runs inside the `app` container.

To stop everything: `docker compose down -v` (`-v` also removes the container-only `node_modules` volume). Your TODOs stay saved in `src/db`.

## The API

| Method | URL | What it does |
|---|---|---|
| GET | `/todos` | Returns all TODOs, oldest first |
| POST | `/todos` | Saves a new TODO |

```bash
# list all TODOs
curl http://localhost:8000/todos

# add a TODO
curl -X POST http://localhost:8000/todos \
     -H "Content-Type: application/json" \
     -d '{"description": "Buy milk"}'
```

| Status | When |
|---|---|
| `200` | List returned |
| `201` | TODO saved; returns `{"id": "...", "description": "..."}` |
| `400` | Description is missing, empty or longer than 255 characters, or the JSON is invalid |
| `415` | The body is not JSON |
| `429` | More than 120 requests a minute from one address |
| `503` | MongoDB cannot be reached |

Every error has the same shape: `{"error": "message"}`.

## What happens when you add a TODO

1. You type a TODO and click **Add**. Empty text is stopped right there.
2. React sends `POST /todos` to the backend.
3. Django checks the text, then saves it in MongoDB.
4. React asks for the list again (`GET /todos`), so the page always shows what is really in the database.

## Project structure

```
docker-compose.yml          starts the 3 containers
Dockerfile                  image for the Django api
docs/                       architecture diagram
src/
  requirements.txt          Python packages
  rest/
    rest/                   Django project: settings, root urls
      settings.py           all config, read from environment variables
      db.py                 one shared MongoDB connection
      errors.py             turns every error into {"error": ...}; an unreachable database into 503
    todos/                  the TODO feature (a Django app)
      repository.py         TodoRepository interface + MongoTodoRepository
      views.py              checks the request, calls the repository
      urls.py               /todos route; creates the repository and passes it to the view
      tests.py              backend tests
  app/src/                  React frontend
    api/todoApi.js          calls the backend
    hooks/useTodos.js       list, loading and error state
    components/             TodoForm, TodoList, Alert
    App.jsx                 the page (one card)
    App.test.jsx            frontend tests
```

## How the backend is designed

- **One job per piece.** The view handles HTTP, the repository talks to MongoDB, `errors.py` handles errors, `settings.py` holds config.
- **The view depends on an interface, not on MongoDB.** `TodoListView` only knows `TodoRepository` (an abstract class with `all()` and `add()`). `todos/urls.py` creates a `MongoTodoRepository` and passes it in with `as_view(repository=...)`.
- **Easy to test and to change.** The tests pass a `FakeRepository` instead of MongoDB. Moving to another database means writing one new repository class; the view does not change.
- **Errors in one place.** `errors.py` is DRF's exception handler, so every view gets the same `{"error": ...}` answers and the same 503 when MongoDB can't be reached.

## Run the tests and linters

```bash
docker exec api python manage.py test      # backend: 10 tests (one uses the real MongoDB)
docker exec app npm test                   # frontend: 6 tests
docker exec app npm run lint               # ESLint, including the React hooks rules
```

The view tests use a fake repository, so they don't need MongoDB. The frontend tests fake the network calls.

## What I changed in the Docker setup, and why

The original setup no longer built, so I fixed it and moved everything to current versions.

| Change | Why |
|---|---|
| MongoDB runs from the official `mongo:9.0` image, with a healthcheck | The old Dockerfile installed MongoDB 4.4, which needs `libssl1.1`, and current Debian doesn't have it. The healthcheck lets the api wait until MongoDB is ready. |
| React app runs from the official `node:26-slim` image, with `npm ci` | Create React App is deprecated and doesn't run on new Node versions, so the app now uses **Vite**. `npm ci` installs the exact versions from `package-lock.json`. |
| `node_modules` stays inside the container | It isn't written into your folder, and Linux packages don't mix with the ones for your own OS. |
| The api image is `python:3.14-slim` with 4 packages and runs as a non-root user | The old list had about 80 packages the app never used. Not running as root is safer. |
| `.dockerignore` | The build only needs `requirements.txt`, not the whole folder (or the MongoDB data). |
| Ports are published on `127.0.0.1` only | Before, anyone on the same Wi‑Fi could reach MongoDB, which has no password. |
| Config comes from environment variables | `DJANGO_DEBUG`, `DJANGO_SECRET_KEY`, `DJANGO_ALLOWED_HOSTS`, `CORS_ALLOWED_ORIGINS`, `MONGO_URI`, `MONGO_DB`. Without `DJANGO_DEBUG=1` the api refuses to start unless a real secret key is set. |
| Removed the `/tmp` mount and SQLite | Nothing used them. Django has no SQL database now; all data is in MongoDB. |

The rules of the task are still followed: React uses hooks only, the data is stored only in MongoDB (no Django models, serializers or SQLite), and everything runs in Docker.

## Useful commands

```bash
docker logs -f --tail=100 api      # see the backend logs (or: app, mongo)
docker exec -it api bash           # open a shell inside a container
docker restart api                 # restart one container
docker compose down                # stop everything
```

**If `docker compose build` can't download anything:** your Wi‑Fi may use the same IP range as Docker's network (`172.17.x.x`). Build the image with the host network instead, then start as usual:

```bash
docker build --network=host -t "$(docker compose config --images | grep api)" .
docker compose up -d
```
