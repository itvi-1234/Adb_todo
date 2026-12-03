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
   You should see `app`, `api` and `mongo`.
5. Open http://localhost:3000. The first start takes a minute, because `npm install` runs inside the `app` container.

To stop everything: `docker compose down`. Your TODOs stay saved in `src/db`.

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

| Answer | When |
|---|---|
| `200` | List returned |
| `201` | TODO saved; returns `{"id": "...", "description": "..."}` |
| `400` | Description is empty or longer than 255 characters |
| `503` | MongoDB cannot be reached |

## What happens when you add a TODO

1. You type a TODO and click **Add ToDo!**. Empty text is stopped right there.
2. React sends `POST /todos` to the backend.
3. Django checks the text, then saves it in MongoDB with the time it was created.
4. React asks for the list again (`GET /todos`), so the page always shows what is really in the database.

## Project structure

```
docker-compose.yml        starts the 3 containers
Dockerfile                image for the Django api
docs/                     architecture diagram (interactive page + Excalidraw file)
src/
  requirements.txt        Python packages (4 only)
  rest/rest/              Django backend
    urls.py               /todos route
    views.py              handles the request: checks input, returns answers and errors
    repositories.py       all MongoDB queries (list, create)
    db.py                 one shared MongoDB connection
    tests.py              backend tests
  app/                    React frontend
    src/api/todoApi.js        calls the backend
    src/hooks/useTodos.js     keeps the list, loading and error state
    src/components/           TodoList and TodoForm
    src/App.jsx               puts the page together
    src/App.test.jsx          frontend tests
```

## Run the tests

```bash
docker exec api python manage.py test     # backend: 6 tests
docker exec app npm test -- --run         # frontend: 5 tests
```

The backend tests use a fake repository, so they don't need MongoDB. The frontend tests fake the network calls.

## What I changed in the Docker setup, and why

The original setup no longer built, so I fixed it and moved everything to current versions.

| Change | Why |
|---|---|
| MongoDB runs from the official `mongo:9.0` image | The old Dockerfile installed MongoDB 4.4, which needs `libssl1.1`. The current Debian base image doesn't have it, so the build failed. |
| React app runs from the official `node:26-slim` image | Create React App (`react-scripts`) is deprecated and doesn't run on new Node versions, so the app now uses **Vite**. |
| The api image is `python:3.14-slim` with 4 packages | The old list had about 80 packages the app never used (Jupyter, pandas…). The build is now much smaller and faster. |
| Removed `easy_install pip` | `easy_install` no longer exists, and pip already comes with the Python image. |
| CORS allows only `http://localhost:3000` | Before, any website could call the API. |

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
