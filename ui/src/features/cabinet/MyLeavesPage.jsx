import React, { useEffect, useState } from "react";
import api, { extractErrorMessage } from "../../api/client";
import Layout from "../../components/layout";

export default function MyLeavesPage() {
  const [leaves, setLeaves] = useState([]);
  const [leaveType, setLeaveType] = useState("vacation");
  const [startDate, setStartDate] = useState("");
  const [endDate, setEndDate] = useState("");
  const [reason, setReason] = useState("");
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  const loadLeaves = async () => {
    try {
      const { data } = await api.get("/api/leaves/me");
      setLeaves(data);
    } catch (err) {
      setError(extractErrorMessage(err));
    }
  };

  useEffect(() => {
    loadLeaves();
  }, []);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setMessage("");
    try {
      await api.post("/api/leaves", {
        leave_type: leaveType,
        start_date: startDate,
        end_date: endDate,
        reason,
      });
      setMessage("Request submitted and routed to Department Manager.");
      setStartDate("");
      setEndDate("");
      setReason("");
      loadLeaves();
    } catch (err) {
      setError(extractErrorMessage(err));
    }
  };

  return (
    <Layout title="Leaves, Sick Leaves & Business Trips">
      {error && <div className="alert-error">{error}</div>}
      {message && <div className="alert-success">{message}</div>}

      <div className="card">
        <h3>Submit New Request</h3>
        <form onSubmit={handleSubmit}>
          <div className="form-grid">
            <div className="form-group">
              <label>Type</label>
              <select value={leaveType} onChange={(e) => setLeaveType(e.target.value)}>
                <option value="vacation">Vacation</option>
                <option value="sick">Sick Leave</option>
                <option value="business_trip">Business Trip</option>
              </select>
            </div>
            <div className="form-group">
              <label>Start Date</label>
              <input
                type="date"
                value={startDate}
                onChange={(e) => setStartDate(e.target.value)}
                required
              />
            </div>
            <div className="form-group">
              <label>End Date</label>
              <input
                type="date"
                value={endDate}
                onChange={(e) => setEndDate(e.target.value)}
                required
              />
            </div>
          </div>
          <div className="form-group">
            <label>Reason / Destination</label>
            <textarea
              rows="2"
              value={reason}
              onChange={(e) => setReason(e.target.value)}
              placeholder="Provide details for manager and HR approval..."
              required
            />
          </div>
          <button className="btn" type="submit">
            Submit Request
          </button>
        </form>
      </div>

      <div className="card">
        <h3>My Request History</h3>
        <table>
          <thead>
            <tr>
              <th>Type</th>
              <th>Period</th>
              <th>Reason</th>
              <th>Current Approver</th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody>
            {leaves.length === 0 ? (
              <tr>
                <td colSpan="5" style={{ color: "var(--muted)" }}>
                  No leave requests submitted yet.
                </td>
              </tr>
            ) : (
              leaves.map((req) => (
                <tr key={req.id}>
                  <td>{req.leave_type.replace("_", " ")}</td>
                  <td>
                    {req.start_date} — {req.end_date}
                  </td>
                  <td>{req.reason}</td>
                  <td>{req.current_approver_role}</td>
                  <td>
                    <span className={`badge badge-${req.status}`}>{req.status}</span>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </Layout>
  );
}
