import { formatDateTime } from '../utils/format.js';

export default function CommentList({ comments }) {
  if (comments.length === 0) {
    return <p className="muted" data-testid="comments-empty">No comments yet.</p>;
  }
  return (
    <ul className="comment-list">
      {comments.map((comment) => (
        <li
          key={comment.id}
          className={comment.is_internal ? 'comment internal' : 'comment'}
          data-testid="comment-item"
          data-comment-id={comment.id}
          data-internal={comment.is_internal ? 'true' : 'false'}
        >
          <div className="comment-head">
            <strong data-testid="comment-author">{comment.author.full_name}</strong>
            <span className="muted">{formatDateTime(comment.created_at)}</span>
            {comment.is_internal && (
              <span className="badge internal-badge" data-testid="comment-internal-badge">
                Internal note
              </span>
            )}
          </div>
          <p className="comment-body" data-testid="comment-body">{comment.body}</p>
        </li>
      ))}
    </ul>
  );
}
