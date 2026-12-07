import { useCallback, useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import apiClient from "../api/client";
import { PriorityBadge, StatusBadge } from "../components/Badges";
import { useAuth } from "../context/AuthContext";

const LIFECYCLE_STEPS = ["Open", "Assigned", "In Progress", "Resolved", "Closed"];
const NEXT_STATUS = {
  Assigned: "In Progress",
  "In Progress": "Resolved",
  Resolved: "Closed",
};

export function RequestDetailPage() {
  const { id } = useParams();
  const { user } = useAuth();
  const navigate = useNavigate();

  const [request, setRequest] = useState(null);
  const [comments, setComments] = useState([]);
  const [engineers, setEngineers] = useState([]);
  const [selectedEngineer, setSelectedEngineer] = useState("");
  const [resolutionNotes, setResolutionNotes] = useState("");
  const [commentText, setCommentText] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [actionMsg, setActionMsg] = useState("");

  const loadData = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      const [reqRes, comRes] = await Promise.all([
        apiClient.get(`/requests/${id}`),
        apiClient.get(`/requests/${id}/comments`),
      ]);
      setRequest(reqRes.data);
      setComments(comRes.data);
      setResolutionNotes(reqRes.data.resolution_notes || "");
      setSelectedEngineer(reqRes.data.engineer_id || "");

      if (user?.role === "Engineer") {
        const engRes = await apiClient.get("/engineers");
        setEngineers(engRes.data);
      }
    } catch (err) {
      setError(err.response?.data?.detail || "Failed to load request details.");
    } finally {
      setLoading(false);
    }
  }, [id, user?.role]);

  useEffect(() => {
    loadData();
  }, [loadData]);

  const handleAssign = async () => {
    if (!selectedEngineer) return;
    setActionMsg("");
    setError("");
    try {
      const res = await apiClient.patch(`/requests/${id}/assign`, {
        engineer_id: selectedEngineer,
      });
      setRequest(res.data);
      setActionMsg(`Assigned to ${selectedEngineer}.`);
    } catch (err) {
      setError(err.response?.data?.detail || "Failed to assign engineer.");
    }
  };

  const handleTransition = async (nextStatus) => {
    setActionMsg("");
    setError("");
    try {
      const res = await apiClient.patch(`/requests/${id}/status`, {
        status: nextStatus,
        resolution_notes: resolutionNotes || undefined,
      });
      setRequest(res.data);
      setActionMsg(`Status updated to ${nextStatus}.`);
    } catch (err) {
      setError(err.response?.data?.detail || "Failed to update status.");
    }
  };

  const handleDelete = async () => {
    try {
      await apiClient.delete(`/requests/${id}`);
      navigate("/requests");
    } catch (err) {
      setError(err.response?.data?.detail || "Failed to delete request.");
    }
  };

  const handleComment = async (e) => {
    e.preventDefault();
    if (!commentText.trim()) return;
    setError("");
    try {
      const res = await apiClient.post(`/requests/${id}/comments`, {
        comment: commentText.trim(),
      });
      setComments((prev) => [...prev, res.data]);
      setCommentText("");
    } catch (err) {
      setError(err.response?.data?.detail || "Failed to post comment.");
    }
  };

  if (loading) return <div className="container"><p>Loading request details...</p></div>;
  if (error && !request) return <div className="container"><div className="alert alert-error">{error}</div></div>;
  if (!request) return null;

  const nextStatus = NEXT_STATUS[request.status];

  return (
    <div className="container">
      <div style={{ marginBottom: "1rem" }}>
        <Link to="/requests">← Back to Service Requests</Link>
      </div>

      {error && <div className="alert alert-error">{error}</div>}
      {actionMsg && <div className="alert alert-success">{actionMsg}</div>}

      <div className="card" style={{ marginBottom: "1rem" }}>
        <div style={{ display: "flex", justifyContent: "space-between", flexWrap: "wrap", gap: "0.75rem" }}>
          <div>
            <h1 style={{ margin: 0, fontSize: "1.4rem" }}>
              {request.request_id}: {request.title}
            </h1>
            <p style={{ color: "var(--muted)", margin: "0.3rem 0 0" }}>
              Asset: {request.asset_type} ({request.asset_id}) · Raised by {request.employee_name} ({request.employee_id})
            </p>
          </div>
          <div style={{ display: "flex", gap: "0.5rem", alignItems: "center" }}>
            <PriorityBadge priority={request.priority} />
            <StatusBadge status={request.status} />
          </div>
        </div>

        <div className="stepper">
          {LIFECYCLE_STEPS.map((step) => (
            <span
              key={step}
              className={`step-pill ${request.status === step ? "active" : ""}`}
            >
              {step}
            </span>
          ))}
        </div>

        <p><strong>Description:</strong> {request.description}</p>
        <p><strong>Assigned Engineer:</strong> {request.engineer_name ? `${request.engineer_name} (${request.engineer_id})` : "Not Assigned"}</p>
        {request.resolution_notes && (
          <p><strong>Resolution Notes:</strong> {request.resolution_notes}</p>
        )}

        <div style={{ display: "flex", gap: "0.75rem", flexWrap: "wrap", marginTop: "1rem" }}>
          {(request.status === "Open" || user?.role === "Engineer") && (
            <Link to={`/requests/${request.request_id}/edit`} className="btn btn-secondary">
              Edit Request
            </Link>
          )}
          {user?.role === "Engineer" && request.status === "Open" && (
            <button type="button" className="btn btn-danger" onClick={handleDelete}>
              Delete Open Request
            </button>
          )}
        </div>
      </div>

      {user?.role === "Engineer" && (
        <div className="card" style={{ marginBottom: "1rem" }}>
          <h3 style={{ marginTop: 0 }}>Engineer Controls</h3>
          <div style={{ display: "flex", gap: "0.75rem", flexWrap: "wrap", alignItems: "center", marginBottom: "1rem" }}>
            <select
              className="form-control"
              style={{ width: "auto", minWidth: 220 }}
              value={selectedEngineer}
              onChange={(e) => setSelectedEngineer(e.target.value)}
            >
              <option value="">-- Select Engineer --</option>
              {engineers.map((eng) => (
                <option key={eng.engineer_id} value={eng.engineer_id}>
                  {eng.engineer_id} - {eng.name}
                </option>
              ))}
            </select>
            <button type="button" className="btn" onClick={handleAssign} disabled={!selectedEngineer}>
              Assign Engineer
            </button>
          </div>

          {nextStatus && (
            <div style={{ display: "flex", gap: "0.75rem", flexWrap: "wrap", alignItems: "center" }}>
              <input
                className="form-control"
                style={{ flex: 1, minWidth: 240 }}
                value={resolutionNotes}
                onChange={(e) => setResolutionNotes(e.target.value)}
                placeholder="Optional resolution notes..."
              />
              <button
                type="button"
                className="btn"
                onClick={() => handleTransition(nextStatus)}
              >
                Move to {nextStatus}
              </button>
            </div>
          )}
        </div>
      )}

      <div className="card">
        <h3 style={{ marginTop: 0 }}>Comments ({comments.length})</h3>
        {comments.length === 0 ? (
          <p style={{ color: "var(--muted)" }}>No comments yet.</p>
        ) : (
          <ul style={{ listStyle: "none", padding: 0, margin: "0 0 1rem" }}>
            {comments.map((c) => (
              <li
                key={c.comment_id}
                style={{
                  padding: "0.75rem",
                  borderBottom: "1px solid var(--border)",
                }}
              >
                <div style={{ fontSize: "0.85rem", fontWeight: 600 }}>
                  {c.author_name} ({c.author_id} · {c.author_role})
                </div>
                <div style={{ marginTop: "0.25rem" }}>{c.comment}</div>
              </li>
            ))}
          </ul>
        )}

        <form onSubmit={handleComment} style={{ display: "flex", gap: "0.5rem" }}>
          <input
            className="form-control"
            value={commentText}
            onChange={(e) => setCommentText(e.target.value)}
            placeholder="Write a comment..."
          />
          <button type="submit" className="btn">
            Post
          </button>
        </form>
      </div>
    </div>
  );
}
