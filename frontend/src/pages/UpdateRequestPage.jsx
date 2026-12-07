import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import apiClient from "../api/client";

export function UpdateRequestPage() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [form, setForm] = useState({ title: "", description: "", priority: "Medium" });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    apiClient
      .get(`/requests/${id}`)
      .then((res) => {
        setForm({
          title: res.data.title,
          description: res.data.description,
          priority: res.data.priority,
        });
      })
      .catch((err) => setError(err.response?.data?.detail || "Failed to load request."))
      .finally(() => setLoading(false));
  }, [id]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    if (form.title.trim().length < 5) {
      setError("Issue title must contain at least 5 characters.");
      return;
    }
    if (form.description.trim().length < 10) {
      setError("Description must contain at least 10 characters.");
      return;
    }

    try {
      await apiClient.put(`/requests/${id}`, form);
      navigate(`/requests/${id}`);
    } catch (err) {
      setError(err.response?.data?.detail || "Failed to update request.");
    }
  };

  if (loading) return <div className="container"><p>Loading...</p></div>;

  return (
    <div className="container">
      <div className="card" style={{ maxWidth: 640, margin: "0 auto" }}>
        <h2 style={{ marginTop: 0 }}>Update Request {id}</h2>
        {error && <div className="alert alert-error">{error}</div>}
        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label htmlFor="upd_title">Issue Title</label>
            <input
              id="upd_title"
              className="form-control"
              value={form.title}
              onChange={(e) => setForm({ ...form, title: e.target.value })}
            />
          </div>
          <div className="form-group">
            <label htmlFor="upd_desc">Description</label>
            <textarea
              id="upd_desc"
              rows={4}
              className="form-control"
              value={form.description}
              onChange={(e) => setForm({ ...form, description: e.target.value })}
            />
          </div>
          <div className="form-group">
            <label htmlFor="upd_priority">Priority</label>
            <select
              id="upd_priority"
              className="form-control"
              value={form.priority}
              onChange={(e) => setForm({ ...form, priority: e.target.value })}
            >
              <option value="Low">Low</option>
              <option value="Medium">Medium</option>
              <option value="High">High</option>
              <option value="Critical">Critical</option>
            </select>
          </div>
          <div style={{ display: "flex", gap: "0.75rem" }}>
            <button type="submit" className="btn">Save Changes</button>
            <button type="button" className="btn btn-secondary" onClick={() => navigate(-1)}>
              Cancel
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
