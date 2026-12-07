import { Link } from 'react-router-dom';

export default function NotFoundPage() {
  return (
    <div className="container narrow" data-testid="not-found-page">
      <div className="card">
        <h1>Page not found</h1>
        <p>The page you are looking for does not exist.</p>
        <Link to="/dashboard">Go to dashboard</Link>
      </div>
    </div>
  );
}
