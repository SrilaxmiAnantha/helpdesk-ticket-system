import { useState } from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import ErrorMessage from '../components/ErrorMessage.jsx';
import { useAuth } from '../context/AuthContext.jsx';

const DEMO_ACCOUNTS = [
  ['Admin', 'admin@helpdesk.test', 'Admin@123'],
  ['Agent', 'agent1@helpdesk.test', 'Agent@123'],
  ['Customer', 'customer@helpdesk.test', 'Customer@123'],
];

export default function LoginPage() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [submitting, setSubmitting] = useState(false);

  async function handleSubmit(event) {
    event.preventDefault();
    setError('');
    setSubmitting(true);
    try {
      await login(email, password);
      navigate(location.state?.from?.pathname ?? '/dashboard', { replace: true });
    } catch (err) {
      setError(err.message);
      setSubmitting(false);
    }
  }

  return (
    <div className="auth-page">
      <div className="card auth-card">
        <h1>Sign in</h1>
        <ErrorMessage message={error} testId="login-error" />
        <form className="form" data-testid="login-form" onSubmit={handleSubmit}>
          <label>
            Email
            <input type="email" required data-testid="login-email" value={email} onChange={(e) => setEmail(e.target.value)} />
          </label>
          <label>
            Password
            <input type="password" required data-testid="login-password" value={password} onChange={(e) => setPassword(e.target.value)} />
          </label>
          <button type="submit" className="btn btn-primary" data-testid="login-submit" disabled={submitting}>
            Sign in
          </button>
        </form>
        <p>
          No account? <Link to="/register" data-testid="link-register">Register</Link>
        </p>
        <div className="demo-accounts" data-testid="demo-accounts">
          <strong>Demo accounts</strong>
          <ul>
            {DEMO_ACCOUNTS.map(([role, demoEmail, demoPassword]) => (
              <li key={demoEmail}>
                {role}: <code>{demoEmail}</code> / <code>{demoPassword}</code>
              </li>
            ))}
          </ul>
        </div>
      </div>
    </div>
  );
}
