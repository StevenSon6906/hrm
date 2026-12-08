import React, { useEffect, useState } from "react";
import { NavLink, useNavigate } from "react-router-dom";
import api from "../api/client";
import { useAuth } from "../auth/AuthContext";

export default function Layout({ title, children }) {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [notificationsCount, setNotificationsCount] = useState(0);

  const role = user?.role?.name || "Employee";
  const isHrOrAdmin = role === "HR" || role === "Admin";
  const isAdmin = role === "Admin";

  useEffect(() => {
    api
      .get("/api/leaves/notifications")
      .then((res) => setNotificationsCount(res.data.length))
      .catch(() => {});
  }, []);

  const handleLogout = () => {
    logout();
    navigate("/login");
  };

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div>
          <div className="sidebar-brand">HRM Portal</div>
          <div className="sidebar-role">
            {user?.email} ({role})
          </div>

          <div className="nav-section">Employee Cabinet</div>
          <NavLink to="/cabinet" end className="nav-link">
            Dashboard & Attendance
          </NavLink>
          <NavLink to="/cabinet/leaves" className="nav-link">
            Leaves & Trips
          </NavLink>
          <NavLink to="/cabinet/payroll" className="nav-link">
            Payslips & Documents
          </NavLink>

          {isHrOrAdmin && (
            <>
              <div className="nav-section">HR Workspace</div>
              <NavLink to="/hr/employees" className="nav-link">
                Employees & Schedule
              </NavLink>
              <NavLink to="/hr/leaves" className="nav-link">
                Leave Approvals ({notificationsCount})
              </NavLink>
              <NavLink to="/hr/recruitment" className="nav-link">
                Recruitment
              </NavLink>
              <NavLink to="/hr/documents" className="nav-link">
                HR Documents
              </NavLink>
              <NavLink to="/reports" className="nav-link">
                Payroll & Reports
              </NavLink>
            </>
          )}

          {isAdmin && (
            <>
              <div className="nav-section">Administration</div>
              <NavLink to="/admin" className="nav-link">
                Directories & Roles
              </NavLink>
            </>
          )}
        </div>

        <button className="btn btn-secondary" onClick={handleLogout} style={{ width: "100%" }}>
          Sign Out
        </button>
      </aside>

      <main className="main-content">
        <div className="topbar">
          <h1 className="page-title">{title}</h1>
          <span className="badge">{role}</span>
        </div>
        {children}
      </main>
    </div>
  );
}
