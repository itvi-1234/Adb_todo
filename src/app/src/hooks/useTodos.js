import { useCallback, useEffect, useState } from 'react';
import { createTodo, fetchTodos } from '../api/todoApi';

// Keeps the TODO list in sync with the backend.
export function useTodos() {
  const [todos, setTodos] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState(null);

  const loadTodos = useCallback(async () => {
    setIsLoading(true);
    setError(null);
    try {
      setTodos(await fetchTodos());
    } catch (err) {
      setError(err.message);
    } finally {
      setIsLoading(false);
    }
  }, []);

  useEffect(() => {
    loadTodos();
  }, [loadTodos]);

  // Save the new TODO, then fetch the latest list from the backend.
  // If saving fails the error is thrown, so the form can show it.
  const addTodo = useCallback(
    async (description) => {
      await createTodo(description);
      await loadTodos();
    },
    [loadTodos]
  );

  return { todos, isLoading, error, addTodo };
}
