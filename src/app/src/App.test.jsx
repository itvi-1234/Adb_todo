import { act, render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { afterEach, beforeEach, expect, test, vi } from 'vitest';
import { App } from './App';

function reply(data, status = 200) {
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

async function renderEmptyApp() {
  fetch.mockReturnValueOnce(reply([]));
  render(<App />);
  await screen.findByText(/nothing to do yet/i);
  return {
    user: userEvent.setup(),
    input: screen.getByLabelText(/new todo/i),
    button: screen.getByRole('button', { name: /add/i }),
  };
}

test('shows the TODOs from the API', async () => {
  fetch.mockReturnValueOnce(reply([{ id: '1', description: 'Learn Docker' }]));

  render(<App />);

  expect(await screen.findByText('Learn Docker')).toBeInTheDocument();
  expect(fetch).toHaveBeenCalledWith('http://localhost:8000/todos', expect.anything());
});

test('adds a TODO and reloads the list', async () => {
  const { user, input, button } = await renderEmptyApp();
  fetch
    .mockReturnValueOnce(reply({ id: '1', description: 'Learn React' }, 201))
    .mockReturnValueOnce(reply([{ id: '1', description: 'Learn React' }]));

  await user.type(input, '  Learn React ');
  await user.click(button);

  expect(await screen.findByText('Learn React')).toBeInTheDocument();
  await waitFor(() => expect(button).toBeEnabled());
  expect(input).toHaveValue('');
  expect(input).toHaveFocus();

  const [, options] = fetch.mock.calls[1];
  expect(options.method).toBe('POST');
  expect(JSON.parse(options.body)).toEqual({ description: 'Learn React' });
  expect(fetch).toHaveBeenCalledTimes(3);
});

test('does not send an empty TODO', async () => {
  const { user, button } = await renderEmptyApp();

  await user.click(button);

  expect(await screen.findByRole('alert')).toHaveTextContent(/please enter a todo/i);
  expect(screen.getByLabelText(/new todo/i)).toHaveAttribute('aria-invalid', 'true');
  expect(fetch).toHaveBeenCalledTimes(1);
});

test('shows the API error and keeps the text when saving fails', async () => {
  const { user, input, button } = await renderEmptyApp();
  fetch.mockReturnValueOnce(reply({ error: 'Description must be a non-empty string.' }, 400));

  await user.type(input, 'x');
  await user.click(button);

  expect(await screen.findByRole('alert')).toHaveTextContent('Description must be a non-empty string.');
  expect(input).toHaveValue('x');
});

test('shows an error when the API is down, and can try again', async () => {
  const user = userEvent.setup();
  fetch
    .mockRejectedValueOnce(new TypeError('Failed to fetch'))
    .mockReturnValueOnce(reply([{ id: '1', description: 'Back online' }]));

  render(<App />);
  expect(await screen.findByRole('alert')).toHaveTextContent(/could not reach the server/i);

  await user.click(screen.getByRole('button', { name: /try again/i }));

  expect(await screen.findByText('Back online')).toBeInTheDocument();
  expect(screen.queryByRole('alert')).not.toBeInTheDocument();
});

test('ignores an old list response that arrives late', async () => {
  const user = userEvent.setup();
  let finishFirstLoad;
  fetch
    .mockReturnValueOnce(new Promise((resolve) => (finishFirstLoad = resolve)))
    .mockReturnValueOnce(reply({ id: '1', description: 'Learn React' }, 201))
    .mockReturnValueOnce(reply([{ id: '1', description: 'Learn React' }]));

  render(<App />);
  await user.type(screen.getByLabelText(/new todo/i), 'Learn React');
  await user.click(screen.getByRole('button', { name: /add/i }));
  expect(await screen.findByText('Learn React')).toBeInTheDocument();

  await act(async () => finishFirstLoad(await reply([])));

  expect(screen.getByText('Learn React')).toBeInTheDocument();
});
