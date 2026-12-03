# TODO app (React + Vite)

React frontend for the TODO list. It runs inside the `app` container (see the root `docker-compose.yml`) on http://localhost:3000 and talks to the Django API on http://localhost:8000.

## Structure

```
src/
  api/todoApi.js        calls to the backend (GET / POST /todos)
  hooks/useTodos.js     state of the TODO list: loads it, adds a TODO, reloads it
  components/
    TodoList.jsx        shows the list, a loading message or an error
    TodoForm.jsx        the "Create a ToDo" form
  App.jsx               puts the pieces together
  App.test.jsx          tests (Vitest + Testing Library)
```

## Scripts

Run them inside the container, e.g. `docker exec -it app npm test`.

- `npm start`: dev server on port 3000
- `npm test`: run the tests (`npm test -- --run` to run them once)
- `npm run build`: production build into `dist/`

The backend URL defaults to `http://localhost:8000`; set `VITE_API_URL` to change it.
