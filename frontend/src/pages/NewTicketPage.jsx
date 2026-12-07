import { useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { listCategories } from '../api/categories.js';
import { createTicket } from '../api/tickets.js';
import ErrorMessage from '../components/ErrorMessage.jsx';
import { PRIORITY_LABELS } from '../utils/format.js';

export default function NewTicketPage() {
  const navigate = useNavigate();
  const [categories, setCategories] = useState([]);
  const [title, setTitle] = useState('');
  const [description, setDescription] = useState('');
  const [categoryId, setCategoryId] = useState('');
  const [priority, setPriority] = useState('medium');
  const [error, setError] = useState('');
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => {
    listCategories().then(setCategories).catch((err) => setError(err.message));
  }, []);

  async function handleSubmit(event) {
    event.preventDefault();
    if (title.trim().length < 3) {
      setError('Title must be at least 3 characters.');
      return;
    }
    if (!categoryId) {
      setError('Please select a category.');
      return;
    }
    setError('');
    setSubmitting(true);
    try {
      const ticket = await createTicket({
        title: title.trim(),
        description,
        category_id: Number(categoryId),
        priority,
      });
      navigate(`/tickets/${ticket.id}`);
    } catch (err) {
      setError(err.message);
      setSubmitting(false);
    }
  }

  return (
    <div className="narrow">
      <h1>New ticket</h1>
      <div className="card">
        <ErrorMessage message={error} testId="ticket-form-error" />
        <form className="form" data-testid="ticket-form" onSubmit={handleSubmit} noValidate>
          <label>
            Title
            <input type="text" data-testid="ticket-title-input" value={title} onChange={(e) => setTitle(e.target.value)} />
          </label>
          <label>
            Description
            <textarea rows={6} data-testid="ticket-description-input" value={description} onChange={(e) => setDescription(e.target.value)} />
          </label>
          <label>
            Category
            <select data-testid="ticket-category-select" value={categoryId} onChange={(e) => setCategoryId(e.target.value)}>
              <option value="">Select a category</option>
              {categories.map((category) => (
                <option key={category.id} value={category.id}>{category.name}</option>
              ))}
            </select>
          </label>
          <label>
            Priority
            <select data-testid="ticket-priority-select" value={priority} onChange={(e) => setPriority(e.target.value)}>
              {Object.entries(PRIORITY_LABELS).map(([value, label]) => (
                <option key={value} value={value}>{label}</option>
              ))}
            </select>
          </label>
          <div className="form-actions">
            <Link to="/tickets" className="btn" data-testid="ticket-cancel">Cancel</Link>
            <button type="submit" className="btn btn-primary" data-testid="ticket-submit" disabled={submitting}>
              Create ticket
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
