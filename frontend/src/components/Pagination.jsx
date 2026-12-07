export default function Pagination({ page, pages, onChange }) {
  if (pages <= 1) return null;
  return (
    <div className="pagination" data-testid="pagination">
      <button
        type="button"
        className="btn"
        data-testid="pagination-prev"
        disabled={page <= 1}
        onClick={() => onChange(page - 1)}
      >
        Previous
      </button>
      <span data-testid="pagination-info">
        Page {page} of {pages}
      </span>
      <button
        type="button"
        className="btn"
        data-testid="pagination-next"
        disabled={page >= pages}
        onClick={() => onChange(page + 1)}
      >
        Next
      </button>
    </div>
  );
}
