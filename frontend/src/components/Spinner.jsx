export default function Spinner() {
  return (
    <div className="spinner-wrap" data-testid="loading-spinner" role="status">
      <div className="spinner" />
      <span className="visually-hidden">Loading</span>
    </div>
  );
}
