import { Alert } from './Alert';

export function TodoList({ todos, loading, error, onRetry }) {
  if (todos.length === 0 && !error) {
    return (
      <p className="status">
        {loading ? 'Loading…' : 'Nothing to do yet. Add your first TODO above.'}
      </p>
    );
  }

  return (
    <>
      {error && (
        <Alert>
          {error}{' '}
          <button type="button" className="link-button" onClick={onRetry}>
            Try again
          </button>
        </Alert>
      )}
      <ul className="todo-list">
        {todos.map((todo) => (
          <li key={todo.id}>{todo.description}</li>
        ))}
      </ul>
    </>
  );
}
