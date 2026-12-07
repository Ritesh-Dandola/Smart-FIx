import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import apiClient from "../api/client";
import { PriorityBadge, StatusBadge } from "../components/Badges";
import { useAuth } from "../context/AuthContext";

export function RequestListPage() {
  const { user } = useAuth();
  const [items, setItems] = useState([]);
  const [total, setTotal] = useState(0);
  const [totalPages, setTotalPages] = useState(1);
  const [page, setPage] = useState(1);
  const [statusFilter, setStatusFilter] = useState("");
  const [priorityFilter, setPriorityFilter] = useState("");
  const [sortBy, setSortBy] = useState("created_at");
  const [order, setOrder] = useState("desc");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    async function fetchRequests() {
      setLoading(true);
      setError("");
      try {
        const params = { page, limit: 10, sort_by: sortBy, order };
        if (statusFilter) params.status = statusFilter;
        if (priorityFilter) params.priority = priorityFilter;
        const res = await apiClient.get("/requests", { params });
        if (active) {
          setItems(res.data.items);
          setTotal(res.data.total);
          setTotalPages(res.data.total_pages);
        }
      } catch (err) {
        if (active) setError(err.response?.data?.detail || "Failed to load service requests.");
      } finally {
        if (active) setLoading(false);
      }
    }
    fetchRequests();
    return () => {
      active = false;
    };
  }, [page, statusFilter, priorityFilter, sortBy, order]);

  return (
    <div className="container">
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: "1rem", marginBottom: "1rem" }}>
        <h1 style={{ margin: 0, fontSize: "1.5rem" }}>Service Requests ({total})</h1>
        {user?.role === "Employee" && (
          <Link to="/requests/new" className="btn">
            + New Request
          </Link>
        )}
      </div>

      <div className="card">
        <div className="filters-bar">
          <select
            aria-label="Filter by status"
            className="form-control"
            value={statusFilter}
            onChange={(e) => {
              setStatusFilter(e.target.value);
              setPage(1);
            }}
          >
            <option value="">All Statuses</option>
            <option value="Open">Open</option>
            <option value="Assigned">Assigned</option>
            <option value="In Progress">In Progress</option>
            <option value="Resolved">Resolved</option>
            <option value="Closed">Closed</option>
          </select>

          <select
            aria-label="Filter by priority"
            className="form-control"
            value={priorityFilter}
            onChange={(e) => {
              setPriorityFilter(e.target.value);
              setPage(1);
            }}
          >
            <option value="">All Priorities</option>
            <option value="Low">Low</option>
            <option value="Medium">Medium</option>
            <option value="High">High</option>
            <option value="Critical">Critical</option>
          </select>

          <select
            aria-label="Sort by"
            className="form-control"
            value={sortBy}
            onChange={(e) => setSortBy(e.target.value)}
          >
            <option value="created_at">Sort by Date</option>
            <option value="priority">Sort by Priority</option>
            <option value="status">Sort by Status</option>
            <option value="request_id">Sort by ID</option>
          </select>

          <select
            aria-label="Sort order"
            className="form-control"
            value={order}
            onChange={(e) => setOrder(e.target.value)}
          >
            <option value="desc">Descending</option>
            <option value="asc">Ascending</option>
          </select>
        </div>

        {error && <div className="alert alert-error">{error}</div>}
        {loading && <p>Loading service requests...</p>}

        {!loading && !error && items.length === 0 && (
          <p style={{ color: "var(--muted)" }}>No service requests match the selected filters.</p>
        )}

        {!loading && !error && items.length > 0 && (
          <>
            <div className="table-wrapper">
              <table>
                <thead>
                  <tr>
                    <th>Request ID</th>
                    <th>Employee</th>
                    <th>Asset</th>
                    <th>Issue</th>
                    <th>Priority</th>
                    <th>Status</th>
                    <th>Engineer</th>
                    <th>Action</th>
                  </tr>
                </thead>
                <tbody>
                  {items.map((req) => (
                    <tr key={req.request_id}>
                      <td><strong>{req.request_id}</strong></td>
                      <td>{req.employee_name || req.employee_id}</td>
                      <td>{req.asset_type || "Asset"} ({req.asset_id})</td>
                      <td>{req.title}</td>
                      <td><PriorityBadge priority={req.priority} /></td>
                      <td><StatusBadge status={req.status} /></td>
                      <td>{req.engineer_id || "Not Assigned"}</td>
                      <td>
                        <Link to={`/requests/${req.request_id}`}>View</Link>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            <div className="pagination">
              <span style={{ fontSize: "0.875rem", color: "var(--muted)" }}>
                Page {page} of {totalPages}
              </span>
              <div style={{ display: "flex", gap: "0.5rem" }}>
                <button
                  type="button"
                  className="btn btn-secondary"
                  disabled={page <= 1}
                  onClick={() => setPage((p) => p - 1)}
                >
                  Previous
                </button>
                <button
                  type="button"
                  className="btn btn-secondary"
                  disabled={page >= totalPages}
                  onClick={() => setPage((p) => p + 1)}
                >
                  Next
                </button>
              </div>
            </div>
          </>
        )}
      </div>
    </div>
  );
}
