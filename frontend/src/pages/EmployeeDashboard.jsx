import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import apiClient from "../api/client";
import { PriorityBadge, StatusBadge } from "../components/Badges";
import { useAuth } from "../context/AuthContext";

export function EmployeeDashboard() {
  const { user } = useAuth();
  const [stats, setStats] = useState(null);
  const [requests, setRequests] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    async function load() {
      setLoading(true);
      setError("");
      try {
        const [statsRes, reqRes] = await Promise.all([
          apiClient.get("/requests/stats"),
          apiClient.get("/requests", { params: { page: 1, limit: 5, sort_by: "created_at", order: "desc" } }),
        ]);
        if (active) {
          setStats(statsRes.data);
          setRequests(reqRes.data.items);
        }
      } catch (err) {
        if (active) setError(err.response?.data?.detail || "Failed to load dashboard.");
      } finally {
        if (active) setLoading(false);
      }
    }
    load();
    return () => {
      active = false;
    };
  }, []);

  return (
    <div className="container">
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: "1rem", marginBottom: "1rem" }}>
        <div>
          <h1 style={{ margin: 0, fontSize: "1.5rem" }}>Employee Dashboard</h1>
          <p style={{ margin: "0.25rem 0 0", color: "var(--muted)" }}>
            Welcome, {user?.name} ({user?.user_id} · {user?.department})
          </p>
        </div>
        <Link to="/requests/new" className="btn">
          + Raise Service Request
        </Link>
      </div>

      {error && <div className="alert alert-error">{error}</div>}
      {loading && <p>Loading your service requests...</p>}

      {stats && (
        <div className="stats-grid">
          <div className="stat-card">
            <div className="stat-label">Total Requests</div>
            <div className="stat-value">{stats.total}</div>
          </div>
          <div className="stat-card">
            <div className="stat-label">Open</div>
            <div className="stat-value">{stats.open}</div>
          </div>
          <div className="stat-card">
            <div className="stat-label">Assigned / In Progress</div>
            <div className="stat-value">{stats.assigned + stats.in_progress}</div>
          </div>
          <div className="stat-card">
            <div className="stat-label">Resolved / Closed</div>
            <div className="stat-value">{stats.resolved + stats.closed}</div>
          </div>
        </div>
      )}

      <div className="card">
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "0.75rem" }}>
          <h3 style={{ margin: 0 }}>My Recent Service Requests</h3>
          <Link to="/requests">View All</Link>
        </div>

        {!loading && requests.length === 0 ? (
          <p style={{ color: "var(--muted)" }}>You have not raised any service requests yet.</p>
        ) : (
          <div className="table-wrapper">
            <table>
              <thead>
                <tr>
                  <th>Request ID</th>
                  <th>Asset</th>
                  <th>Issue</th>
                  <th>Priority</th>
                  <th>Status</th>
                  <th>Action</th>
                </tr>
              </thead>
              <tbody>
                {requests.map((req) => (
                  <tr key={req.request_id}>
                    <td><strong>{req.request_id}</strong></td>
                    <td>{req.asset_type || "Asset"} ({req.asset_id})</td>
                    <td>{req.title}</td>
                    <td><PriorityBadge priority={req.priority} /></td>
                    <td><StatusBadge status={req.status} /></td>
                    <td><Link to={`/requests/${req.request_id}`}>Details</Link></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}
