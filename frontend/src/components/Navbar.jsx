import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export function Navbar() {
  const { isAuthenticated, user, logoutUser } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logoutUser();
    navigate("/login");
  };

  const dashboardPath =
    user?.role === "Engineer" ? "/engineer/dashboard" : "/employee/dashboard";

  return (
    <nav className="navbar">
      <Link to={isAuthenticated ? dashboardPath : "/login"} className="navbar-brand">
        <span aria-hidden="true">🔧</span>
        <span>SmartFix</span>
      </Link>

      {isAuthenticated && user ? (
        <div className="navbar-links">
          <Link to={dashboardPath}>Dashboard</Link>
          <Link to="/requests">Requests</Link>
          {user.role === "Employee" && <Link to="/requests/new">New Request</Link>}
          <span style={{ color: "var(--muted)", fontSize: "0.875rem" }}>
            {user.name} ({user.role})
          </span>
          <button type="button" className="btn btn-secondary" onClick={handleLogout}>
            Logout
          </button>
        </div>
      ) : (
        <div className="navbar-links">
          <Link to="/login">Login</Link>
          <Link to="/register">Register</Link>
        </div>
      )}
    </nav>
  );
}
