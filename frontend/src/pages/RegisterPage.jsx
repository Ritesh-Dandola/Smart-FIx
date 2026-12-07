import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import apiClient from "../api/client";

const DEPARTMENTS = [
  "Software Development",
  "Human Resources",
  "Finance",
  "Administration",
  "Technical Support",
];

export function RegisterPage() {
  const [form, setForm] = useState({
    employee_id: "",
    name: "",
    email: "",
    department: "Software Development",
    password: "",
  });
  const [errors, setErrors] = useState({});
  const [apiError, setApiError] = useState("");
  const [success, setSuccess] = useState("");
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  const validate = () => {
    const next = {};
    if (!form.employee_id.trim()) next.employee_id = "Employee ID is required.";
    if (form.name.trim().length < 2) next.name = "Name must be at least 2 characters.";
    if (!form.email.includes("@")) next.email = "Valid email address is required.";
    if (!form.department) next.department = "Department is required.";
    if (form.password.length < 6) next.password = "Password must be at least 6 characters.";
    setErrors(next);
    return Object.keys(next).length === 0;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setApiError("");
    setSuccess("");
    if (!validate()) return;

    setLoading(true);
    try {
      await apiClient.post("/auth/register", {
        ...form,
        employee_id: form.employee_id.trim(),
        name: form.name.trim(),
        email: form.email.trim(),
      });
      setSuccess("Registration successful. Redirecting to login...");
      setTimeout(() => navigate("/login"), 1200);
    } catch (err) {
      setApiError(err.response?.data?.detail || "Registration failed.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="container">
      <div className="card auth-box">
        <h2 style={{ marginTop: 0 }}>Employee Registration</h2>
        {apiError && <div className="alert alert-error">{apiError}</div>}
        {success && <div className="alert alert-success">{success}</div>}

        <form onSubmit={handleSubmit} noValidate>
          <div className="form-group">
            <label htmlFor="employee_id">Employee ID</label>
            <input
              id="employee_id"
              className="form-control"
              value={form.employee_id}
              onChange={(e) => setForm({ ...form, employee_id: e.target.value })}
              placeholder="e.g. EMP107"
            />
            {errors.employee_id && <div className="field-error">{errors.employee_id}</div>}
          </div>

          <div className="form-group">
            <label htmlFor="name">Full Name</label>
            <input
              id="name"
              className="form-control"
              value={form.name}
              onChange={(e) => setForm({ ...form, name: e.target.value })}
              placeholder="Anil Kumar"
            />
            {errors.name && <div className="field-error">{errors.name}</div>}
          </div>

          <div className="form-group">
            <label htmlFor="reg_email">Email Address</label>
            <input
              id="reg_email"
              type="email"
              className="form-control"
              value={form.email}
              onChange={(e) => setForm({ ...form, email: e.target.value })}
              placeholder="anil@example.com"
            />
            {errors.email && <div className="field-error">{errors.email}</div>}
          </div>

          <div className="form-group">
            <label htmlFor="department">Department</label>
            <select
              id="department"
              className="form-control"
              value={form.department}
              onChange={(e) => setForm({ ...form, department: e.target.value })}
            >
              {DEPARTMENTS.map((dept) => (
                <option key={dept} value={dept}>
                  {dept}
                </option>
              ))}
            </select>
            {errors.department && <div className="field-error">{errors.department}</div>}
          </div>

          <div className="form-group">
            <label htmlFor="reg_password">Password</label>
            <input
              id="reg_password"
              type="password"
              className="form-control"
              value={form.password}
              onChange={(e) => setForm({ ...form, password: e.target.value })}
              placeholder="Minimum 6 characters"
            />
            {errors.password && <div className="field-error">{errors.password}</div>}
          </div>

          <button type="submit" className="btn" style={{ width: "100%" }} disabled={loading}>
            {loading ? "Registering..." : "Create Account"}
          </button>
        </form>

        <p style={{ marginTop: "1rem", fontSize: "0.875rem", color: "var(--muted)" }}>
          Already have an account? <Link to="/login">Login</Link>
        </p>
      </div>
    </div>
  );
}
