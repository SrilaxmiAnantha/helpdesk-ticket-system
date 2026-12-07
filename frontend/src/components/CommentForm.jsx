import { useState } from 'react';

// `onSubmit(body, isInternal)` is async and handled by the page (which shows any error).
export default function CommentForm({ isStaff, onSubmit }) {
  const [body, setBody] = useState('');
  const [isInternal, setIsInternal] = useState(false);
  const [submitting, setSubmitting] = useState(false);

  async function handleSubmit(event) {
    event.preventDefault();
    if (!body.trim()) return;
    setSubmitting(true);
    const ok = await onSubmit(body.trim(), isInternal);
    setSubmitting(false);
    if (ok) {
      setBody('');
      setIsInternal(false);
    }
  }

  return (
    <form className="comment-form" data-testid="comment-form" onSubmit={handleSubmit}>
      <textarea
        rows={3}
        placeholder="Write a comment"
        aria-label="Comment"
        data-testid="comment-input"
        value={body}
        onChange={(event) => setBody(event.target.value)}
      />
      <div className="form-actions">
        {isStaff && (
          <label className="checkbox-label">
            <input
              type="checkbox"
              data-testid="comment-internal-checkbox"
              checked={isInternal}
              onChange={(event) => setIsInternal(event.target.checked)}
            />
            Internal note
          </label>
        )}
        <button type="submit" className="btn btn-primary" data-testid="comment-submit" disabled={submitting}>
          Add comment
        </button>
      </div>
    </form>
  );
}
