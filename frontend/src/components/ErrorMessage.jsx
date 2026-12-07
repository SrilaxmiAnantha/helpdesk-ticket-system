export default function ErrorMessage({ message, testId }) {
  if (!message) return null;
  return (
    <div className="error-banner" role="alert" data-testid={testId}>
      {message}
    </div>
  );
}
