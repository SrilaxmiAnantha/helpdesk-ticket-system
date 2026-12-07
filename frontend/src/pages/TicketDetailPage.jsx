import { useCallback, useEffect, useState } from 'react';
import { useParams } from 'react-router-dom';
import {
  addComment,
  assignTicket,
  changeStatus,
  getTicket,
  updateTicket,
} from '../api/tickets.js';
import { listAssignees } from '../api/users.js';
import ActivityList from '../components/ActivityList.jsx';
import CommentForm from '../components/CommentForm.jsx';
import CommentList from '../components/CommentList.jsx';
import ErrorMessage from '../components/ErrorMessage.jsx';
import OverdueBadge from '../components/OverdueBadge.jsx';
import PriorityBadge from '../components/PriorityBadge.jsx';
import Spinner from '../components/Spinner.jsx';
import StatusBadge from '../components/StatusBadge.jsx';
import { useAuth } from '../context/AuthContext.jsx';
import { PRIORITY_LABELS, formatDateTime } from '../utils/format.js';

// Status buttons: target status -> button label and test id.
const STATUS_ACTIONS = {
  in_progress: { label: 'Start work', testId: 'status-action-start' },
  resolved: { label: 'Resolve', testId: 'status-action-resolve' },
  closed: { label: 'Close ticket', testId: 'status-action-close' },
  open: { label: 'Reopen', testId: 'status-action-reopen' },
};

export default function TicketDetailPage() {
  const { id } = useParams();
  const { user, isStaff } = useAuth();
  const [ticket, setTicket] = useState(null);
  const [assignees, setAssignees] = useState([]);
  const [loadError, setLoadError] = useState('');
  const [actionError, setActionError] = useState('');

  useEffect(() => {
    setTicket(null);
    setLoadError('');
    getTicket(id).then(setTicket).catch((err) => setLoadError(err.message));
  }, [id]);

  useEffect(() => {
    if (isStaff) listAssignees().then(setAssignees).catch(() => setAssignees([]));
  }, [isStaff]);

  // Run a mutation that returns the updated ticket; show any error in the action banner.
  const runAction = useCallback(async (action) => {
    setActionError('');
    try {
      setTicket(await action());
      return true;
    } catch (err) {
      setActionError(err.message);
      return false;
    }
  }, []);

  const handleAssign = (value) =>
    runAction(() => assignTicket(ticket.id, value === '' ? null : Number(value)));

  const handleComment = (body, isInternal) =>
    runAction(async () => {
      await addComment(ticket.id, body, isInternal);
      return getTicket(ticket.id);
    });

  if (loadError) return <ErrorMessage message={loadError} />;
  if (!ticket) return <Spinner />;

  const isClosed = ticket.status === 'closed';
  const assignedToMe = ticket.assignee?.id === user.id;

  return (
    <div data-testid="ticket-detail">
      <div className="card">
        <div className="detail-header">
          <h1>
            <span className="muted" data-testid="ticket-id">#{ticket.id}</span>{' '}
            <span data-testid="ticket-title">{ticket.title}</span>
          </h1>
          <div className="badges">
            <StatusBadge status={ticket.status} testId="ticket-status" />
            <PriorityBadge priority={ticket.priority} testId="ticket-priority" />
            {ticket.is_overdue && <OverdueBadge testId="ticket-overdue" />}
          </div>
        </div>

        <p className="description" data-testid="ticket-description">{ticket.description}</p>

        <dl className="meta">
          <dt>Category</dt>
          <dd data-testid="ticket-category">{ticket.category.name}</dd>
          <dt>Requester</dt>
          <dd data-testid="ticket-requester">{ticket.requester.full_name}</dd>
          <dt>Assignee</dt>
          <dd data-testid="ticket-assignee">{ticket.assignee?.full_name ?? 'Unassigned'}</dd>
          <dt>Created</dt>
          <dd data-testid="ticket-created-at">{formatDateTime(ticket.created_at)}</dd>
          <dt>Due</dt>
          <dd data-testid="ticket-due-at">{formatDateTime(ticket.due_at)}</dd>
          {ticket.resolved_at && (
            <>
              <dt>Resolved</dt>
              <dd data-testid="ticket-resolved-at">{formatDateTime(ticket.resolved_at)}</dd>
            </>
          )}
        </dl>
      </div>

      <ErrorMessage message={actionError} testId="ticket-action-error" />

      {isStaff && (
        <div className="card staff-panel" data-testid="staff-panel">
          <h2>Manage</h2>
          <div className="filter-row">
            <label>
              Assignee
              <select
                data-testid="assignee-select"
                value={ticket.assignee?.id ?? ''}
                disabled={isClosed}
                onChange={(e) => handleAssign(e.target.value)}
              >
                <option value="">Unassigned</option>
                {assignees.map((person) => (
                  <option key={person.id} value={person.id}>{person.full_name}</option>
                ))}
              </select>
            </label>
            {!assignedToMe && !isClosed && (
              <button type="button" className="btn" data-testid="assign-to-me-button" onClick={() => handleAssign(user.id)}>
                Assign to me
              </button>
            )}
            <label>
              Priority
              <select
                data-testid="detail-priority-select"
                value={ticket.priority}
                onChange={(e) => runAction(() => updateTicket(ticket.id, { priority: e.target.value }))}
              >
                {Object.entries(PRIORITY_LABELS).map(([value, label]) => (
                  <option key={value} value={value}>{label}</option>
                ))}
              </select>
            </label>
          </div>
        </div>
      )}

      <div className="status-actions" data-testid="status-actions">
        {ticket.allowed_transitions.map((target) => (
          <button
            key={target}
            type="button"
            className="btn btn-primary"
            data-testid={STATUS_ACTIONS[target].testId}
            onClick={() => runAction(() => changeStatus(ticket.id, target))}
          >
            {STATUS_ACTIONS[target].label}
          </button>
        ))}
      </div>

      <section className="card" data-testid="comments-section">
        <h2>Comments</h2>
        <CommentList comments={ticket.comments} />
        {!isClosed && <CommentForm isStaff={isStaff} onSubmit={handleComment} />}
      </section>

      <section className="card">
        <h2>Activity</h2>
        <ActivityList activity={ticket.activity} />
      </section>
    </div>
  );
}
