import { useEffect, useState } from 'react';
import { listUsers, updateUser } from '../api/users.js';
import ErrorMessage from '../components/ErrorMessage.jsx';
import Spinner from '../components/Spinner.jsx';
import { useAuth } from '../context/AuthContext.jsx';

const ROLES = ['customer', 'agent', 'admin'];

export default function AdminUsersPage() {
  const { user: currentUser } = useAuth();
  const [users, setUsers] = useState(null);
  const [error, setError] = useState('');

  useEffect(() => {
    listUsers().then(setUsers).catch((err) => setError(err.message));
  }, []);

  // Send the change straight away and replace the row with the saved user.
  async function saveChange(userId, changes) {
    setError('');
    try {
      const saved = await updateUser(userId, changes);
      setUsers((current) => current.map((item) => (item.id === saved.id ? saved : item)));
    } catch (err) {
      setError(err.message);
    }
  }

  return (
    <div data-testid="admin-users-page">
      <h1>Users</h1>
      <ErrorMessage message={error} testId="admin-users-error" />
      {!users ? (
        <Spinner />
      ) : (
        <div className="card table-wrap">
          <table data-testid="users-table">
            <thead>
              <tr>
                <th>Name</th>
                <th>Email</th>
                <th>Role</th>
                <th>Status</th>
                <th>Action</th>
              </tr>
            </thead>
            <tbody>
              {users.map((item) => {
                const isSelf = item.id === currentUser.id;
                return (
                  <tr key={item.id} data-testid="user-row" data-user-email={item.email}>
                    <td>{item.full_name}</td>
                    <td>{item.email}</td>
                    <td>
                      <select
                        data-testid="user-role-select"
                        aria-label={`Role for ${item.full_name}`}
                        value={item.role}
                        disabled={isSelf}
                        onChange={(e) => saveChange(item.id, { role: e.target.value })}
                      >
                        {ROLES.map((role) => (
                          <option key={role} value={role}>{role}</option>
                        ))}
                      </select>
                    </td>
                    <td>
                      <span className={item.is_active ? 'badge active' : 'badge inactive'} data-testid="user-status-badge">
                        {item.is_active ? 'Active' : 'Inactive'}
                      </span>
                    </td>
                    <td>
                      <button
                        type="button"
                        className="btn btn-small"
                        data-testid="user-active-toggle"
                        disabled={isSelf}
                        onClick={() => saveChange(item.id, { is_active: !item.is_active })}
                      >
                        {item.is_active ? 'Deactivate' : 'Activate'}
                      </button>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
