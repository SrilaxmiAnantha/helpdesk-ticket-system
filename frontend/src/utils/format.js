export const STATUS_LABELS = {
  open: 'Open',
  in_progress: 'In Progress',
  resolved: 'Resolved',
  closed: 'Closed',
};

export const PRIORITY_LABELS = {
  low: 'Low',
  medium: 'Medium',
  high: 'High',
  urgent: 'Urgent',
};

// Same hex values as the CSS variables in global.css (Recharts needs real colour strings).
export const PRIORITY_COLORS = {
  low: '#64748b',
  medium: '#2563eb',
  high: '#ea580c',
  urgent: '#dc2626',
};

export function formatDateTime(iso) {
  if (!iso) return '—';
  return new Date(iso).toLocaleString('en-GB', { dateStyle: 'medium', timeStyle: 'short' });
}

export function formatHours(hours) {
  return hours === null || hours === undefined ? '—' : `${hours} h`;
}
