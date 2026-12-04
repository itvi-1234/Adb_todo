# TODO app (React + Vite)

React frontend for the TODO list. It runs inside the `app` container (see the root `docker-compose.yml`) on http://localhost:3000 and talks to the Django API on http://localhost:8000.

## Structure

```
src/
  api/todoApi.js        calls to the backend (GET / POST /todos)
  hooks/useTodos.js     state of the TODO list: loads it, adds a TODO, reloads it
  components/
    TodoForm.jsx        the input and the Add button
    TodoList.jsx        the list, or a loading, empty or error message
    Alert.jsx           error box, used by both
  App.jsx               the page: one card with the form and the list
  App.test.jsx          tests (Vitest + Testing Library)
```

## Scripts

Run them inside the container, e.g. `docker exec -it app npm test`.

- `npm start`: dev server on port 3000
- `npm test`: run the tests once (`npx vitest` to keep watching)
- `npm run lint`: ESLint, including the React hooks rules
- `npm run build`: production build into `dist/`

The backend URL defaults to `http://localhost:8000`; set `VITE_API_URL` to change it.
