import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Bar, BarChart, CartesianGrid, Cell, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { getDashboard } from '../api/dashboard.js';
import ErrorMessage from '../components/ErrorMessage.jsx';
import OverdueBadge from '../components/OverdueBadge.jsx';
import PriorityBadge from '../components/PriorityBadge.jsx';
import Spinner from '../components/Spinner.jsx';
import StatCard from '../components/StatCard.jsx';
import StatusBadge from '../components/StatusBadge.jsx';
import { useAuth } from '../context/AuthContext.jsx';
import { PRIORITY_COLORS, PRIORITY_LABELS, formatDateTime, formatHours } from '../utils/format.js';

function formatDay(isoDate) {
  return new Date(`${isoDate}T00:00:00`).toLocaleDateString('en-GB', { day: '2-digit', month: 'short' });
}

export default function DashboardPage() {
  const { isStaff } = useAuth();
  const [data, setData] = useState(null);
  const [error, setError] = useState('');

  useEffect(() => {
    getDashboard().then(setData).catch((err) => setError(err.message));
  }, []);

  if (error) return <ErrorMessage message={error} />;
  if (!data) return <Spinner />;

  const perDay = data.created_per_day.map((item) => ({ ...item, label: formatDay(item.date) }));
  const perPriority = Object.entries(data.by_priority).map(([priority, count]) => ({
    priority,
    name: PRIORITY_LABELS[priority],
    count,
  }));

  return (
    <div data-testid="dashboard-page">
      <h1>Dashboard</h1>

      <div className="stat-grid">
        <StatCard label="Total" value={data.total} testId="stat-total" />
        <StatCard label="Open" value={data.by_status.open} testId="stat-open" />
        <StatCard label="In progress" value={data.by_status.in_progress} testId="stat-in-progress" />
        <StatCard label="Resolved" value={data.by_status.resolved} testId="stat-resolved" />
        <StatCard label="Closed" value={data.by_status.closed} testId="stat-closed" />
        <StatCard label="Overdue" value={data.overdue} testId="stat-overdue" />
        <StatCard label="Avg resolution" value={formatHours(data.avg_resolution_hours)} testId="stat-avg-resolution" />
      </div>

      <div className="chart-grid">
        <section className="card">
          <h2>Tickets created (last 14 days)</h2>
          <div data-testid="chart-created-per-day">
            <ResponsiveContainer width="100%" height={260}>
              <BarChart data={perDay}>
                <CartesianGrid strokeDasharray="3 3" vertical={false} />
                <XAxis dataKey="label" fontSize={12} />
                <YAxis allowDecimals={false} fontSize={12} />
                <Tooltip />
                <Bar dataKey="count" name="Tickets" fill="#2563eb" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </section>

        <section className="card">
          <h2>By priority</h2>
          <div data-testid="chart-by-priority">
            <ResponsiveContainer width="100%" height={260}>
              <BarChart data={perPriority}>
                <CartesianGrid strokeDasharray="3 3" vertical={false} />
                <XAxis dataKey="name" fontSize={12} />
                <YAxis allowDecimals={false} fontSize={12} />
                <Tooltip />
                <Bar dataKey="count" name="Tickets">
                  {perPriority.map((item) => (
                    <Cell key={item.priority} fill={PRIORITY_COLORS[item.priority]} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </section>
      </div>

      {isStaff && (
        <section className="card">
          <h2>My queue</h2>
          {data.my_queue.length === 0 ? (
            <p className="muted" data-testid="my-queue-empty">Nothing assigned to you right now.</p>
          ) : (
            <div className="table-wrap">
              <table data-testid="my-queue">
                <thead>
                  <tr>
                    <th>Title</th>
                    <th>Priority</th>
                    <th>Status</th>
                    <th>Due</th>
                  </tr>
                </thead>
                <tbody>
                  {data.my_queue.map((ticket) => (
                    <tr key={ticket.id} data-testid="my-queue-row" data-ticket-id={ticket.id}>
                      <td><Link to={`/tickets/${ticket.id}`}>{ticket.title}</Link></td>
                      <td><PriorityBadge priority={ticket.priority} /></td>
                      <td><StatusBadge status={ticket.status} /></td>
                      <td>
                        {formatDateTime(ticket.due_at)} {ticket.is_overdue && <OverdueBadge />}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </section>
      )}
    </div>
  );
}
