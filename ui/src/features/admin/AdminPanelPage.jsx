import React, { useEffect, useState } from "react";
import api, { extractErrorMessage } from "../../api/client";
import Layout from "../../components/layout";

export default function AdminPanelPage() {
  const [departments, setDepartments] = useState([]);
  const [positions, setPositions] = useState([]);
  const [users, setUsers] = useState([]);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  const [deptForm, setDeptForm] = useState({ name: "", description: "" });
  const [posForm, setPosForm] = useState({
    title: "",
    salary_type: "fixed",
    base_salary: "2000.00",
    hourly_rate: "15.00",
  });

  const loadAdminData = async () => {
    try {
      const [deptRes, posRes, userRes] = await Promise.all([
        api.get("/api/admin/departments"),
        api.get("/api/admin/positions"),
        api.get("/api/admin/users"),
      ]);
      setDepartments(deptRes.data);
      setPositions(posRes.data);
      setUsers(userRes.data);
    } catch (err) {
      setError(extractErrorMessage(err));
    }
  };

  useEffect(() => {
    loadAdminData();
  }, []);

  const handleCreateDept = async (e) => {
    e.preventDefault();
    setError("");
    setMessage("");
    try {
      await api.post("/api/admin/departments", deptForm);
      setDeptForm({ name: "", description: "" });
      setMessage("Department created.");
      loadAdminData();
    } catch (err) {
      setError(extractErrorMessage(err));
    }
  };

  const handleCreatePos = async (e) => {
    e.preventDefault();
    setError("");
    setMessage("");
    try {
      await api.post("/api/admin/positions", {
        ...posForm,
        base_salary: Number(posForm.base_salary),
        hourly_rate: Number(posForm.hourly_rate),
      });
      setPosForm({ title: "", salary_type: "fixed", base_salary: "2000.00", hourly_rate: "15.00" });
      setMessage("Position created.");
      loadAdminData();
    } catch (err) {
      setError(extractErrorMessage(err));
    }
  };

  const handleRoleChange = async (userId, newRole) => {
    setError("");
    setMessage("");
    try {
      await api.patch(`/api/admin/users/${userId}/role`, { role: newRole });
      setMessage(`Updated role for user #${userId}.`);
      loadAdminData();
    } catch (err) {
      setError(extractErrorMessage(err));
    }
  };

  return (
    <Layout title="Admin Panel: Directories & Access Control">
      {error && <div className="alert-error">{error}</div>}
      {message && <div className="alert-success">{message}</div>}

      <div className="grid-2">
        <div className="card">
          <h3>Departments</h3>
          <form onSubmit={handleCreateDept} style={{ marginBottom: 16 }}>
            <div className="form-grid">
              <div className="form-group">
                <label>Name</label>
                <input
                  value={deptForm.name}
                  onChange={(e) => setDeptForm({ ...deptForm, name: e.target.value })}
                  required
                />
              </div>
              <div className="form-group">
                <label>Description</label>
                <input
                  value={deptForm.description}
                  onChange={(e) => setDeptForm({ ...deptForm, description: e.target.value })}
                />
              </div>
            </div>
            <button className="btn" type="submit">
              Add Department
            </button>
          </form>

          <table>
            <thead>
              <tr>
                <th>ID</th>
                <th>Name</th>
                <th>Description</th>
              </tr>
            </thead>
            <tbody>
              {departments.map((d) => (
                <tr key={d.id}>
                  <td>{d.id}</td>
                  <td>{d.name}</td>
                  <td>{d.description || "—"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        <div className="card">
          <h3>Positions & Salary Rates</h3>
          <form onSubmit={handleCreatePos} style={{ marginBottom: 16 }}>
            <div className="form-grid">
              <div className="form-group">
                <label>Title</label>
                <input
                  value={posForm.title}
                  onChange={(e) => setPosForm({ ...posForm, title: e.target.value })}
                  required
                />
              </div>
              <div className="form-group">
                <label>Salary Strategy</label>
                <select
                  value={posForm.salary_type}
                  onChange={(e) => setPosForm({ ...posForm, salary_type: e.target.value })}
                >
                  <option value="fixed">Fixed Monthly</option>
                  <option value="hourly">Hourly Rate</option>
                </select>
              </div>
              <div className="form-group">
                <label>Base Salary ($)</label>
                <input
                  type="number"
                  step="0.01"
                  value={posForm.base_salary}
                  onChange={(e) => setPosForm({ ...posForm, base_salary: e.target.value })}
                />
              </div>
              <div className="form-group">
                <label>Hourly Rate ($)</label>
                <input
                  type="number"
                  step="0.01"
                  value={posForm.hourly_rate}
                  onChange={(e) => setPosForm({ ...posForm, hourly_rate: e.target.value })}
                />
              </div>
            </div>
            <button className="btn" type="submit">
              Add Position
            </button>
          </form>

          <table>
            <thead>
              <tr>
                <th>Title</th>
                <th>Type</th>
                <th>Base</th>
                <th>Hourly</th>
              </tr>
            </thead>
            <tbody>
              {positions.map((p) => (
                <tr key={p.id}>
                  <td>{p.title}</td>
                  <td>{p.salary_type}</td>
                  <td>${p.base_salary}</td>
                  <td>${p.hourly_rate}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      <div className="card">
        <h3>System Users & Roles</h3>
        <table>
          <thead>
            <tr>
              <th>ID</th>
              <th>Email</th>
              <th>Current Role</th>
              <th>Change Role</th>
            </tr>
          </thead>
          <tbody>
            {users.map((u) => (
              <tr key={u.id}>
                <td>{u.id}</td>
                <td>{u.email}</td>
                <td>
                  <span className="badge">{u.role?.name}</span>
                </td>
                <td>
                  <select
                    style={{ width: 160 }}
                    value={u.role?.name}
                    onChange={(e) => handleRoleChange(u.id, e.target.value)}
                  >
                    <option value="Employee">Employee</option>
                    <option value="HR">HR</option>
                    <option value="Admin">Admin</option>
                  </select>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </Layout>
  );
}
