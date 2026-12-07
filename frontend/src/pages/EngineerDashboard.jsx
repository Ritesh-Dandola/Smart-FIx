import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import apiClient from "../api/client";
import { PriorityBadge, StatusBadge } from "../components/Badges";
import { StatusDonutChart } from "../components/StatusDonutChart";
import { useAuth } from "../context/AuthContext";

export function EngineerDashboard() {
  const { user } = useAuth();
  const [stats, setStats] = useState(null);
  const [requests, setRequests] = useState([]);
  const [health, setHealth] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    async function load() {
      setLoading(true);
      setError("");
      try {
        const [statsRes, reqRes, healthRes] = await Promise.all([
          apiClient.get("/requests/stats"),
          apiClient.get("/requests", { params: { page: 1, limit: 8, sort_by: "created_at", order: "desc" } }),
          apiClient.get("/health").catch(() => ({ data: { status: "Unhealthy", database: "Disconnected" } })),
        ]);
        if (active) {
          setStats(statsRes.data);
          setRequests(reqRes.data.items);
          setHealth(healthRes.data);
        }
      } catch (err) {
        if (active) setError(err.response?.data?.detail || "Failed to load engineer dashboard.");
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
          <h1 style={{ margin: 0, fontSize: "1.5rem" }}>Support Engineer Dashboard</h1>
          <p style={{ margin: "0.25rem 0 0", color: "var(--muted)" }}>
            {user?.name} ({user?.user_id} · {user?.specialization})
          </p>
        </div>
        <span className={`badge ${health?.status === "Healthy" ? "badge-resolved" : "badge-critical"}`}>
          ● {health?.status === "Healthy" ? "Online" : "Degraded"}
        </span>
      </div>

      {error && <div className="alert alert-error">{error}</div>}
      {loading && <p>Loading enterprise service metrics...</p>}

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
            <div className="stat-label">Assigned</div>
            <div className="stat-value">{stats.assigned}</div>
          </div>
          <div className="stat-card">
            <div className="stat-label">In Progress</div>
            <div className="stat-value">{stats.in_progress}</div>
          </div>
          <div className="stat-card">
            <div className="stat-label">Resolved</div>
            <div className="stat-value">{stats.resolved}</div>
          </div>
          <div className="stat-card">
            <div className="stat-label">Closed</div>
            <div className="stat-value">{stats.closed}</div>
          </div>
        </div>
      )}

      <div className="dashboard-split">
        <StatusDonutChart stats={stats} />
        <div className="card">
          <h3 style={{ marginTop: 0 }}>Production System Status</h3>
          <ul style={{ listStyle: "none", padding: 0, margin: 0 }}>
            {[
              ["Frontend Application", "Operational"],
              ["Backend REST API", health?.status === "Healthy" ? "Operational" : "Degraded"],
              ["PostgreSQL Database", health?.database === "Connected" ? "Operational" : "Disconnected"],
              ["CI/CD Pipeline", "Operational"],
              ["Uptime Monitoring", "Operational"],
            ].map(([name, state]) => (
              <li
                key={name}
                style={{
                  display: "flex",
                  justifyContent: "space-between",
                  padding: "0.55rem 0",
                  borderBottom: "1px solid var(--border)",
                  fontSize: "0.9rem",
                }}
              >
                <span>{name}</span>
                <span style={{ color: state === "Operational" ? "var(--success)" : "var(--danger)", fontWeight: 600 }}>
                  {state}
                </span>
              </li>
            ))}
          </ul>
        </div>
      </div>

      <div className="card">
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "0.75rem" }}>
          <h3 style={{ margin: 0 }}>Recent Service Requests</h3>
          <Link to="/requests">Manage All Requests</Link>
        </div>

        <div className="table-wrapper">
          <table>
            <thead>
              <tr>
                <th>Request ID</th>
                <th>Employee</th>
                <th>Issue</th>
                <th>Priority</th>
                <th>Status</th>
                <th>Engineer</th>
                <th>Action</th>
              </tr>
            </thead>
            <tbody>
              {requests.map((req) => (
                <tr key={req.request_id}>
                  <td><strong>{req.request_id}</strong></td>
                  <td>{req.employee_name || req.employee_id}</td>
                  <td>{req.title}</td>
                  <td><PriorityBadge priority={req.priority} /></td>
                  <td><StatusBadge status={req.status} /></td>
                  <td>{req.engineer_id || "Unassigned"}</td>
                  <td><Link to={`/requests/${req.request_id}`}>Manage</Link></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
