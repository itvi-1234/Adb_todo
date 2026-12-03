export function TodoList({ todos, isLoading, error }) {
  if (error) {
    return (
      <p className="error" role="alert">
        {error}
      </p>
    );
  }

  if (isLoading && todos.length === 0) {
    return <p>Loading TODOs...</p>;
  }

  if (todos.length === 0) {
    return <p>No TODOs yet. Add one below!</p>;
  }

  return (
    <ul className="todo-list">
      {todos.map((todo) => (
        <li key={todo.id}>{todo.description}</li>
      ))}
    </ul>
  );
}
