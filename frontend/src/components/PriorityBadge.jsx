import { PRIORITY_LABELS } from '../utils/format.js';

export default function PriorityBadge({ priority, testId = 'priority-badge' }) {
  return (
    <span className={`badge priority-${priority}`} data-testid={testId} data-priority={priority}>
      {PRIORITY_LABELS[priority]}
    </span>
  );
}
