import React, { useEffect, useState } from "react";
import api, { extractErrorMessage } from "../../api/client";
import Layout from "../../components/layout";

export default function LeaveApprovalsPage() {
  const [requests, setRequests] = useState([]);
  const [notifications, setNotifications] = useState([]);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  const loadData = async () => {
    try {
      const [reqRes, notifRes] = await Promise.all([
        api.get("/api/leaves"),
        api.get("/api/leaves/notifications"),
      ]);
      setRequests(reqRes.data);
      setNotifications(notifRes.data);
    } catch (err) {
      setError(extractErrorMessage(err));
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const handleAction = async (id, action) => {
    setError("");
    setMessage("");
    try {
      await api.post(`/api/leaves/${id}/${action}`);
      setMessage(`Request #${id} processed (${action}).`);
      loadData();
    } catch (err) {
      setError(extractErrorMessage(err));
    }
  };

  return (
    <Layout title="Leave Approval Queue (Chain of Responsibility)">
      {error && <div className="alert-error">{error}</div>}
      {message && <div className="alert-success">{message}</div>}

      <div className="card">
        <h3>Employee Leave, Sick & Trip Requests</h3>
        <table>
          <thead>
            <tr>
              <th>ID</th>
              <th>Employee ID</th>
              <th>Type</th>
              <th>Dates</th>
              <th>Reason</th>
              <th>Approver Stage</th>
              <th>Status</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {requests.map((req) => {
              const isFinal = req.status === "approved" || req.status === "rejected";
              return (
                <tr key={req.id}>
                  <td>#{req.id}</td>
                  <td>{req.employee_id}</td>
                  <td>{req.leave_type.replace("_", " ")}</td>
                  <td>
                    {req.start_date} — {req.end_date}
                  </td>
                  <td>{req.reason}</td>
                  <td>{req.current_approver_role}</td>
                  <td>
                    <span className={`badge badge-${req.status}`}>{req.status}</span>
                  </td>
                  <td>
                    {!isFinal ? (
                      <div className="btn-group">
                        <button
                          className="btn btn-sm btn-success"
                          onClick={() => handleAction(req.id, "approve")}
                        >
                          Approve Step
                        </button>
                        <button
                          className="btn btn-sm btn-danger"
                          onClick={() => handleAction(req.id, "reject")}
                        >
                          Reject
                        </button>
                      </div>
                    ) : (
                      <span style={{ color: "var(--muted)", fontSize: "0.85rem" }}>Closed</span>
                    )}
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>

      <div className="card">
        <h3>System Event Log (Observer Pattern)</h3>
        {notifications.length === 0 ? (
          <p style={{ color: "var(--muted)", margin: 0 }}>No domain events recorded yet.</p>
        ) : (
          <table>
            <thead>
              <tr>
                <th>Event</th>
                <th>Message</th>
                <th>Timestamp</th>
              </tr>
            </thead>
            <tbody>
              {notifications.slice().reverse().map((n, idx) => (
                <tr key={idx}>
                  <td>
                    <span className="badge">{n.event}</span>
                  </td>
                  <td>{n.message}</td>
                  <td>{new Date(n.timestamp).toLocaleString()}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </Layout>
  );
}
