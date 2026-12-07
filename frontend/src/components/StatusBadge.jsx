import { STATUS_LABELS } from '../utils/format.js';

export default function StatusBadge({ status, testId = 'status-badge' }) {
  return (
    <span className={`badge status-${status}`} data-testid={testId} data-status={status}>
      {STATUS_LABELS[status]}
    </span>
  );
}
