import React, { useEffect, useState } from "react";
import api, { extractErrorMessage } from "../../api/client";
import Layout from "../../components/layout";

export default function CabinetDashboardPage() {
  const [profile, setProfile] = useState(null);
  const [attendance, setAttendance] = useState([]);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  const loadData = async () => {
    try {
      const [profileRes, attRes] = await Promise.all([
        api.get("/api/employees/me"),
        api.get("/api/attendance/me"),
      ]);
      setProfile(profileRes.data);
      setAttendance(attRes.data);
    } catch (err) {
      setError(extractErrorMessage(err));
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const handleCheckIn = async () => {
    setError("");
    setMessage("");
    try {
      await api.post("/api/attendance/check-in");
      setMessage("Checked in successfully for today.");
      loadData();
    } catch (err) {
      setError(extractErrorMessage(err));
    }
  };

  const handleCheckOut = async () => {
    setError("");
    setMessage("");
    try {
      await api.post("/api/attendance/check-out");
      setMessage("Checked out successfully.");
      loadData();
    } catch (err) {
      setError(extractErrorMessage(err));
    }
  };

  return (
    <Layout title="Employee Dashboard">
      {error && <div className="alert-error">{error}</div>}
      {message && <div className="alert-success">{message}</div>}

      {profile && (
        <div className="grid-3">
          <div className="card">
            <div className="stat-label">Employee</div>
            <div style={{ fontWeight: 700, fontSize: "1.15rem", marginTop: 4 }}>
              {profile.first_name} {profile.last_name}
            </div>
            <div className="stat-label" style={{ marginTop: 4 }}>
              {profile.department?.name} — {profile.position?.title}
            </div>
          </div>

          <div className="card">
            <div className="stat-label">Vacation Balance</div>
            <div className="stat-value">{profile.vacation_days_balance} days</div>
          </div>

          <div className="card">
            <div className="stat-label" style={{ marginBottom: 10 }}>
              Daily Time Tracking
            </div>
            <div className="btn-group">
              <button className="btn btn-success" onClick={handleCheckIn}>
                Check In
              </button>
              <button className="btn btn-secondary" onClick={handleCheckOut}>
                Check Out
              </button>
            </div>
          </div>
        </div>
      )}

      <div className="card">
        <h3>Attendance Log</h3>
        <table>
          <thead>
            <tr>
              <th>Date</th>
              <th>Scheduled Hours</th>
              <th>Check In</th>
              <th>Check Out</th>
            </tr>
          </thead>
          <tbody>
            {attendance.length === 0 ? (
              <tr>
                <td colSpan="4" style={{ color: "var(--muted)" }}>
                  No attendance records yet.
                </td>
              </tr>
            ) : (
              attendance.map((item) => (
                <tr key={item.id}>
                  <td>{item.work_date}</td>
                  <td>{item.scheduled_hours} h</td>
                  <td>{new Date(item.check_in).toLocaleString()}</td>
                  <td>{item.check_out ? new Date(item.check_out).toLocaleString() : "Active shift"}</td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </Layout>
  );
}
