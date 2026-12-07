export default function OverdueBadge({ testId = 'overdue-badge' }) {
  return (
    <span className="badge overdue" data-testid={testId}>
      Overdue
    </span>
  );
}
