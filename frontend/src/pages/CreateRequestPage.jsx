import { useState } from "react";
import { useNavigate } from "react-router-dom";
import apiClient from "../api/client";
import { useAuth } from "../context/AuthContext";

export function CreateRequestPage() {
  const { user } = useAuth();
  const navigate = useNavigate();

  const [form, setForm] = useState({
    asset_type: "Laptop",
    asset_id: "",
    title: "",
    description: "",
    priority: "",
  });
  const [errors, setErrors] = useState({});
  const [submitError, setSubmitError] = useState("");
  const [successMsg, setSuccessMsg] = useState("");
  const [loading, setLoading] = useState(false);

  const validate = () => {
    const next = {};
    if (!form.asset_type) {
      next.asset_type = "Please select a valid asset type.";
    }
    if (!form.asset_id.trim()) {
      next.asset_id = "Asset ID is required.";
    }
    if (form.title.trim().length < 5) {
      next.title = "Issue title must contain at least 5 characters.";
    } else if (form.title.trim().length > 100) {
      next.title = "Issue title cannot exceed 100 characters.";
    }
    if (form.description.trim().length < 10) {
      next.description = "Description must contain at least 10 characters.";
    } else if (form.description.trim().length > 500) {
      next.description = "Description cannot exceed 500 characters.";
    }
    if (!form.priority) {
      next.priority = "Please select a valid priority.";
    }
    setErrors(next);
    return Object.keys(next).length === 0;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setSubmitError("");
    setSuccessMsg("");

    if (!validate()) {
      setSubmitError("Service request submission failed.");
      return;
    }

    setLoading(true);
    try {
      const res = await apiClient.post("/requests", {
        asset_type: form.asset_type,
        asset_id: form.asset_id.trim(),
        title: form.title.trim(),
        description: form.description.trim(),
        priority: form.priority,
      });
      setSuccessMsg(`Service request ${res.data.request_id} created successfully.`);
      setTimeout(() => navigate(`/requests/${res.data.request_id}`), 900);
    } catch (err) {
      setSubmitError(err.response?.data?.detail || "Service request submission failed.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="container">
      <div className="card" style={{ maxWidth: 680, margin: "0 auto" }}>
        <h2 style={{ marginTop: 0 }}>Raise Service Request</h2>
        <p style={{ color: "var(--muted)", fontSize: "0.9rem" }}>
          Submitting as <strong>{user?.name}</strong> ({user?.user_id} · {user?.department})
        </p>

        {submitError && <div className="alert alert-error">{submitError}</div>}
        {successMsg && <div className="alert alert-success">{successMsg}</div>}

        <form onSubmit={handleSubmit} noValidate>
          <div className="form-group">
            <label htmlFor="asset_type">Asset Type</label>
            <select
              id="asset_type"
              className="form-control"
              value={form.asset_type}
              onChange={(e) => setForm({ ...form, asset_type: e.target.value })}
            >
              <option value="Laptop">Laptop</option>
              <option value="Desktop">Desktop</option>
              <option value="Monitor">Monitor</option>
              <option value="Printer">Printer</option>
              <option value="Networking">Networking</option>
            </select>
            {errors.asset_type && <div className="field-error">{errors.asset_type}</div>}
          </div>

          <div className="form-group">
            <label htmlFor="asset_id">Asset ID</label>
            <input
              id="asset_id"
              className="form-control"
              value={form.asset_id}
              onChange={(e) => setForm({ ...form, asset_id: e.target.value })}
              placeholder="e.g. LAP2045"
            />
            {errors.asset_id && <div className="field-error">{errors.asset_id}</div>}
          </div>

          <div className="form-group">
            <label htmlFor="title">Issue Title</label>
            <input
              id="title"
              className="form-control"
              value={form.title}
              onChange={(e) => setForm({ ...form, title: e.target.value })}
              placeholder="5 to 100 characters"
            />
            {errors.title && <div className="field-error">{errors.title}</div>}
          </div>

          <div className="form-group">
            <label htmlFor="description">Description</label>
            <textarea
              id="description"
              rows={4}
              className="form-control"
              value={form.description}
              onChange={(e) => setForm({ ...form, description: e.target.value })}
              placeholder="Describe the issue in detail (10 to 500 characters)"
            />
            {errors.description && <div className="field-error">{errors.description}</div>}
          </div>

          <div className="form-group">
            <label htmlFor="priority">Priority</label>
            <select
              id="priority"
              className="form-control"
              value={form.priority}
              onChange={(e) => setForm({ ...form, priority: e.target.value })}
            >
              <option value="">-- Select Priority --</option>
              <option value="Low">Low</option>
              <option value="Medium">Medium</option>
              <option value="High">High</option>
              <option value="Critical">Critical</option>
            </select>
            {errors.priority && <div className="field-error">{errors.priority}</div>}
          </div>

          <div style={{ display: "flex", gap: "0.75rem" }}>
            <button type="submit" className="btn" disabled={loading}>
              {loading ? "Submitting..." : "Submit Request"}
            </button>
            <button
              type="button"
              className="btn btn-secondary"
              onClick={() => navigate(-1)}
            >
              Cancel
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
