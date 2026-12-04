const API_URL = import.meta.env.VITE_API_URL ?? 'http://localhost:8000';
const TIMEOUT_MS = 10_000;

async function request(path, options = {}) {
  let response;
  try {
    response = await fetch(`${API_URL}${path}`, {
      ...options,
      signal: AbortSignal.timeout(TIMEOUT_MS),
    });
  } catch (error) {
    throw new Error('Could not reach the server. Please try again.', { cause: error });
  }

  const data = await response.json().catch(() => null);
  if (!response.ok) {
    throw new Error(data?.error ?? `Request failed (${response.status}).`);
  }
  return data;
}

export async function fetchTodos() {
  const todos = await request('/todos');
  if (!Array.isArray(todos)) {
    throw new Error('Unexpected response from the server.');
  }
  return todos;
}

export function createTodo(description) {
  return request('/todos', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ description }),
  });
}
