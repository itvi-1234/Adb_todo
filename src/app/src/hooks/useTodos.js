import { useCallback, useEffect, useState } from 'react';
import { createTodo, fetchTodos } from '../api/todoApi';

export function useTodos() {
  const [todos, setTodos] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [version, setVersion] = useState(0);

  useEffect(() => {
    // Ignore a response that arrives after a newer request (or after unmount).
    let stale = false;

    fetchTodos()
      .then((data) => {
        if (stale) return;
        setTodos(data);
        setError(null);
      })
      .catch((err) => {
        if (!stale) setError(err.message);
      })
      .finally(() => {
        if (!stale) setLoading(false);
      });

    return () => {
      stale = true;
    };
  }, [version]);

  const reload = useCallback(() => {
    setLoading(true);
    setError(null);
    setVersion((v) => v + 1);
  }, []);

  const add = useCallback(
    async (description) => {
      await createTodo(description);
      reload();
    },
    [reload]
  );

  return { todos, loading, error, add, reload };
}
