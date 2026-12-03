import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { afterEach, beforeEach, expect, test, vi } from 'vitest';
import App from './App';

// Builds a fake fetch() response.
function jsonResponse(data, status = 200) {
  return Promise.resolve({
    ok: status >= 200 && status < 300,
    status,
    json: () => Promise.resolve(data),
  });
}

beforeEach(() => {
  vi.stubGlobal('fetch', vi.fn());
});

afterEach(() => {
  vi.unstubAllGlobals();
});

test('shows the TODOs from the backend', async () => {
  fetch.mockReturnValueOnce(jsonResponse([{ id: '1', description: 'Learn Docker' }]));

  render(<App />);

  expect(await screen.findByText('Learn Docker')).toBeInTheDocument();
  expect(fetch.mock.calls[0][0]).toBe('http://localhost:8000/todos');
});

test('adds a TODO and then reloads the list from the backend', async () => {
  const user = userEvent.setup();
  fetch
    .mockReturnValueOnce(jsonResponse([])) // first load
    .mockReturnValueOnce(jsonResponse({ id: '1', description: 'Learn React' }, 201)) // POST
    .mockReturnValueOnce(jsonResponse([{ id: '1', description: 'Learn React' }])); // reload

  render(<App />);
  await screen.findByText(/no todos yet/i);

  const input = screen.getByLabelText(/todo:/i);
  const button = screen.getByRole('button', { name: /add todo/i });
  await user.type(input, '  Learn React ');
  await user.click(button);

  expect(await screen.findByText('Learn React')).toBeInTheDocument();
  await waitFor(() => expect(button).toBeEnabled());
  expect(input).toHaveValue('');

  const [, postOptions] = fetch.mock.calls[1];
  expect(postOptions.method).toBe('POST');
  expect(JSON.parse(postOptions.body)).toEqual({ description: 'Learn React' });
  expect(fetch).toHaveBeenCalledTimes(3);
});

test('does not send an empty TODO', async () => {
  const user = userEvent.setup();
  fetch.mockReturnValueOnce(jsonResponse([]));

  render(<App />);
  await screen.findByText(/no todos yet/i);
  await user.click(screen.getByRole('button', { name: /add todo/i }));

  expect(await screen.findByRole('alert')).toHaveTextContent(/please enter a todo/i);
  expect(fetch).toHaveBeenCalledTimes(1);
});

test('shows the error message from the backend when saving fails', async () => {
  const user = userEvent.setup();
  fetch
    .mockReturnValueOnce(jsonResponse([]))
    .mockReturnValueOnce(jsonResponse({ error: "'description' is required." }, 400));

  render(<App />);
  await screen.findByText(/no todos yet/i);
  await user.type(screen.getByLabelText(/todo:/i), 'x');
  await user.click(screen.getByRole('button', { name: /add todo/i }));

  expect(await screen.findByRole('alert')).toHaveTextContent("'description' is required.");
});

test('shows an error when the backend cannot be reached', async () => {
  fetch.mockRejectedValueOnce(new TypeError('Failed to fetch'));

  render(<App />);

  expect(await screen.findByRole('alert')).toHaveTextContent(/could not connect/i);
});
