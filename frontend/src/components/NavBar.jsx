import { NavLink, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext.jsx';

export default function NavBar() {
  const { user, isAdmin, logout } = useAuth();
  const navigate = useNavigate();

  function handleLogout() {
    logout();
    navigate('/login');
  }

  return (
    <nav className="navbar" data-testid="nav-bar">
      <div className="navbar-inner">
        <span className="brand">Helpdesk</span>
        <div className="nav-links">
          <NavLink to="/dashboard" data-testid="nav-link-dashboard">Dashboard</NavLink>
          <NavLink to="/tickets" end data-testid="nav-link-tickets">Tickets</NavLink>
          <NavLink to="/tickets/new" data-testid="nav-link-new-ticket">New ticket</NavLink>
          {isAdmin && (
            <>
              <NavLink to="/admin/users" data-testid="nav-link-admin-users">Users</NavLink>
              <NavLink to="/admin/categories" data-testid="nav-link-admin-categories">
                Categories
              </NavLink>
            </>
          )}
        </div>
        <div className="nav-user">
          <span data-testid="nav-user-name">{user.full_name}</span>
          <span className="role-tag" data-testid="nav-user-role">{user.role}</span>
          <button type="button" className="btn btn-small" data-testid="logout-button" onClick={handleLogout}>
            Logout
          </button>
        </div>
      </div>
    </nav>
  );
}
