import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import ErrorMessage from '../components/ErrorMessage.jsx';
import { useAuth } from '../context/AuthContext.jsx';

export default function RegisterPage() {
  const { register } = useAuth();
  const navigate = useNavigate();
  const [fullName, setFullName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [submitting, setSubmitting] = useState(false);

  async function handleSubmit(event) {
    event.preventDefault();
    setError('');
    setSubmitting(true);
    try {
      await register({ full_name: fullName, email, password });
      navigate('/dashboard', { replace: true });
    } catch (err) {
      setError(err.message);
      setSubmitting(false);
    }
  }

  return (
    <div className="auth-page">
      <div className="card auth-card">
        <h1>Create account</h1>
        <ErrorMessage message={error} testId="register-error" />
        <form className="form" data-testid="register-form" onSubmit={handleSubmit}>
          <label>
            Full name
            <input type="text" required data-testid="register-name" value={fullName} onChange={(e) => setFullName(e.target.value)} />
          </label>
          <label>
            Email
            <input type="email" required data-testid="register-email" value={email} onChange={(e) => setEmail(e.target.value)} />
          </label>
          <label>
            Password (8 characters or more)
            <input type="password" required data-testid="register-password" value={password} onChange={(e) => setPassword(e.target.value)} />
          </label>
          <button type="submit" className="btn btn-primary" data-testid="register-submit" disabled={submitting}>
            Create account
          </button>
        </form>
        <p>
          Already registered? <Link to="/login" data-testid="link-login">Sign in</Link>
        </p>
      </div>
    </div>
  );
}
