import { useId, useRef, useState } from 'react';
import { Alert } from './Alert';

const MAX_LENGTH = 255; // same limit as the API

export function TodoForm({ onAdd }) {
  const [text, setText] = useState('');
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState(null);
  const inputRef = useRef(null);
  const id = useId();

  async function handleSubmit(event) {
    event.preventDefault();
    const description = text.trim();
    if (!description) {
      setError('Please enter a TODO.');
      return;
    }

    setSaving(true);
    setError(null);
    try {
      await onAdd(description);
      setText('');
    } catch (err) {
      setError(err.message);
    } finally {
      setSaving(false);
      inputRef.current?.focus();
    }
  }

  return (
    <form className="todo-form" onSubmit={handleSubmit}>
      <div className="todo-form__row">
        <label htmlFor={id} className="visually-hidden">
          New TODO
        </label>
        <input
          id={id}
          ref={inputRef}
          className="input"
          placeholder="What needs to be done?"
          autoComplete="off"
          maxLength={MAX_LENGTH}
          value={text}
          onChange={(event) => setText(event.target.value)}
          aria-invalid={Boolean(error)}
          aria-describedby={error ? `${id}-error` : undefined}
        />
        <button type="submit" className="button" disabled={saving}>
          {saving ? 'Adding…' : 'Add'}
        </button>
      </div>
      {error && <Alert id={`${id}-error`}>{error}</Alert>}
    </form>
  );
}
