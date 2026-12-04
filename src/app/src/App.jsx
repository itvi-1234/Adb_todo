import './App.css';
import { TodoForm } from './components/TodoForm';
import { TodoList } from './components/TodoList';
import { useTodos } from './hooks/useTodos';

export function App() {
  const { todos, loading, error, add, reload } = useTodos();

  return (
    <main className="page">
      <section className="card" aria-labelledby="title">
        <header className="card__header">
          <h1 id="title">TODOs</h1>
          {todos.length > 0 && <span className="badge">{todos.length}</span>}
        </header>
        <TodoForm onAdd={add} />
        <TodoList todos={todos} loading={loading} error={error} onRetry={reload} />
      </section>
    </main>
  );
}
