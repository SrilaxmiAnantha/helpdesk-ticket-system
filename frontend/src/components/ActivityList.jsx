import { PRIORITY_LABELS, STATUS_LABELS, formatDateTime } from '../utils/format.js';

function describe(activity) {
  const { action, from_value: from, to_value: to } = activity;
  if (action === 'created') return 'created the ticket';
  if (action === 'status_changed') {
    return `changed status from ${STATUS_LABELS[from] ?? from} to ${STATUS_LABELS[to] ?? to}`;
  }
  if (action === 'assigned') return `changed assignee from ${from} to ${to}`;
  if (action === 'priority_changed') {
    return `changed priority from ${PRIORITY_LABELS[from] ?? from} to ${PRIORITY_LABELS[to] ?? to}`;
  }
  return action;
}

export default function ActivityList({ activity }) {
  return (
    <ul className="activity-list" data-testid="activity-list">
      {activity.map((entry) => (
        <li key={entry.id} data-testid="activity-item" data-action={entry.action}>
          {entry.actor.full_name} {describe(entry)} · {formatDateTime(entry.created_at)}
        </li>
      ))}
    </ul>
  );
}
