import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import { extractErrorMessage } from "../../api/client";
import { useAuth } from "../../auth/AuthContext";

export default function LoginPage() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState("hr.demo@example.com");
  const [password, setPassword] = useState("HrDemo123!");
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setSubmitting(true);
    try {
      const user = await login(email, password);
      const role = user.role?.name;
      if (role === "Admin") {
        navigate("/admin");
      } else if (role === "HR") {
        navigate("/hr/employees");
      } else {
        navigate("/cabinet");
      }
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setSubmitting(false);
    }
  };

  const fillDemo = (demoEmail, demoPass) => {
    setEmail(demoEmail);
    setPassword(demoPass);
  };

  return (
    <div className="login-wrapper">
      <div className="login-card">
        <h2 style={{ marginTop: 0, marginBottom: 6 }}>HRM System</h2>
        <p style={{ color: "var(--muted)", marginTop: 0, marginBottom: 20, fontSize: "0.9rem" }}>
          Sign in to access your workspace
        </p>

        {error && <div className="alert-error">{error}</div>}

        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label htmlFor="email">Email</label>
            <input
              id="email"
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
            />
          </div>
          <div className="form-group">
            <label htmlFor="password">Password</label>
            <input
              id="password"
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
            />
          </div>
          <button className="btn" type="submit" style={{ width: "100%" }} disabled={submitting}>
            {submitting ? "Signing in..." : "Sign In"}
          </button>
        </form>

        <div style={{ marginTop: 20, borderTop: "1px solid var(--border)", paddingTop: 14 }}>
          <div style={{ fontSize: "0.8rem", color: "var(--muted)", marginBottom: 8 }}>
            Quick fill demo accounts:
          </div>
          <div className="btn-group">
            <button
              type="button"
              className="btn btn-secondary btn-sm"
              onClick={() => fillDemo("admin.demo@example.com", "Admin123!")}
            >
              Admin
            </button>
            <button
              type="button"
              className="btn btn-secondary btn-sm"
              onClick={() => fillDemo("hr.demo@example.com", "HrDemo123!")}
            >
              HR Manager
            </button>
            <button
              type="button"
              className="btn btn-secondary btn-sm"
              onClick={() => fillDemo("employee.demo@example.com", "EmpDemo123!")}
            >
              Employee
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
