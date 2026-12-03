// All calls to the Django backend live here, so components never deal with fetch directly.
const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';
const TODOS_URL = `${API_BASE_URL}/todos`;

async function request(url, options) {
  let response;
  try {
    response = await fetch(url, options);
  } catch (networkError) {
    throw new Error('Could not connect to the server. Please try again.');
  }

  const data = await response.json().catch(() => null);
  if (!response.ok) {
    throw new Error(data?.error || `Request failed with status ${response.status}.`);
  }
  return data;
}

export function fetchTodos() {
  return request(TODOS_URL);
}

export function createTodo(description) {
  return request(TODOS_URL, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ description }),
  });
}
