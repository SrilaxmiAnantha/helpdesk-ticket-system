import { useEffect, useState } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import { listCategories } from '../api/categories.js';
import { listTickets } from '../api/tickets.js';
import { listAssignees } from '../api/users.js';
import ErrorMessage from '../components/ErrorMessage.jsx';
import OverdueBadge from '../components/OverdueBadge.jsx';
import Pagination from '../components/Pagination.jsx';
import PriorityBadge from '../components/PriorityBadge.jsx';
import Spinner from '../components/Spinner.jsx';
import StatusBadge from '../components/StatusBadge.jsx';
import TicketFilters from '../components/TicketFilters.jsx';
import { useAuth } from '../context/AuthContext.jsx';
import { formatDateTime } from '../utils/format.js';

const PAGE_SIZE = 10;

export default function TicketsPage() {
  const { isStaff } = useAuth();
  const [searchParams, setSearchParams] = useSearchParams();
  const [result, setResult] = useState(null);
  const [categories, setCategories] = useState([]);
  const [assignees, setAssignees] = useState([]);
  const [error, setError] = useState('');

  // All filter, sort and page state lives in the URL.
  const values = {
    q: searchParams.get('q') ?? '',
    status: searchParams.get('status') ?? '',
    priority: searchParams.get('priority') ?? '',
    category_id: searchParams.get('category_id') ?? '',
    assignee: searchParams.get('assignee') ?? '',
    overdue: searchParams.get('overdue') ?? '',
    sort: searchParams.get('sort') ?? '-created_at',
  };
  const page = Number(searchParams.get('page')) || 1;
  const query = searchParams.toString();

  useEffect(() => {
    listCategories().then(setCategories).catch((err) => setError(err.message));
    if (isStaff) listAssignees().then(setAssignees).catch((err) => setError(err.message));
  }, [isStaff]);

  useEffect(() => {
    const params = Object.fromEntries(new URLSearchParams(query));
    listTickets({ ...params, page_size: PAGE_SIZE })
      .then((data) => {
        setResult(data);
        setError('');
      })
      .catch((err) => setError(err.message));
  }, [query]);

  // Set one param (empty removes it). Changing a filter always goes back to page 1.
  function updateParam(key, value) {
    const next = new URLSearchParams(searchParams);
    if (value) next.set(key, value);
    else next.delete(key);
    if (key !== 'page') next.delete('page');
    setSearchParams(next);
  }

  return (
    <div data-testid="tickets-page">
      <div className="page-header">
        <div>
          <h1>Tickets</h1>
          {result && <span className="muted" data-testid="tickets-total">{result.total} tickets</span>}
        </div>
        <Link to="/tickets/new" className="btn btn-primary" data-testid="new-ticket-button">
          New ticket
        </Link>
      </div>

      <TicketFilters
        values={values}
        categories={categories}
        assignees={assignees}
        isStaff={isStaff}
        onChange={updateParam}
        onSearch={(text) => updateParam('q', text)}
        onClear={() => setSearchParams({})}
      />

      <ErrorMessage message={error} />

      {!result ? (
        <Spinner />
      ) : result.items.length === 0 ? (
        <p className="card muted" data-testid="tickets-empty">No tickets match your filters.</p>
      ) : (
        <div className="card table-wrap">
          <table data-testid="tickets-table">
            <thead>
              <tr>
                <th>#</th>
                <th>Title</th>
                <th>Status</th>
                <th>Priority</th>
                <th>Category</th>
                <th>Requester</th>
                <th>Assignee</th>
                <th>Due</th>
                <th>Created</th>
              </tr>
            </thead>
            <tbody>
              {result.items.map((ticket) => (
                <tr key={ticket.id} data-testid="ticket-row" data-ticket-id={ticket.id}>
                  <td>{ticket.id}</td>
                  <td>
                    <Link to={`/tickets/${ticket.id}`} data-testid="ticket-row-title">{ticket.title}</Link>
                  </td>
                  <td><StatusBadge status={ticket.status} testId="ticket-row-status" /></td>
                  <td><PriorityBadge priority={ticket.priority} testId="ticket-row-priority" /></td>
                  <td data-testid="ticket-row-category">{ticket.category.name}</td>
                  <td>{ticket.requester.full_name}</td>
                  <td data-testid="ticket-row-assignee">{ticket.assignee?.full_name ?? 'Unassigned'}</td>
                  <td>
                    {formatDateTime(ticket.due_at)}{' '}
                    {ticket.is_overdue && <OverdueBadge testId="ticket-row-overdue" />}
                  </td>
                  <td>{formatDateTime(ticket.created_at)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {result && (
        <Pagination page={result.page} pages={result.pages} onChange={(next) => updateParam('page', String(next))} />
      )}
    </div>
  );
}
