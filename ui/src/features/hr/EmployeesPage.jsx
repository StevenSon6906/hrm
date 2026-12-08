import React, { useEffect, useState } from "react";
import api, { extractErrorMessage } from "../../api/client";
import Layout from "../../components/layout";

export default function EmployeesPage() {
  const [employees, setEmployees] = useState([]);
  const [departments, setDepartments] = useState([]);
  const [positions, setPositions] = useState([]);
  const [filterDept, setFilterDept] = useState("");
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  const [newEmp, setNewEmp] = useState({
    user_id: "",
    first_name: "",
    last_name: "",
    phone: "",
    department_id: "",
    position_id: "",
    vacation_days_balance: 24,
  });

  const [schedule, setSchedule] = useState({
    employee_id: "",
    work_date: "",
    scheduled_hours: "8.00",
  });

  const loadAll = async (deptId = filterDept) => {
    try {
      const query = deptId ? `?department_id=${deptId}` : "";
      const [empRes, deptRes, posRes] = await Promise.all([
        api.get(`/api/employees${query}`),
        api.get("/api/admin/departments"),
        api.get("/api/admin/positions"),
      ]);
      setEmployees(empRes.data);
      setDepartments(deptRes.data);
      setPositions(posRes.data);
    } catch (err) {
      setError(extractErrorMessage(err));
    }
  };

  useEffect(() => {
    loadAll();
  }, []);

  const handleCreateEmployee = async (e) => {
    e.preventDefault();
    setError("");
    setMessage("");
    try {
      await api.post("/api/employees", {
        ...newEmp,
        user_id: Number(newEmp.user_id),
        department_id: Number(newEmp.department_id),
        position_id: Number(newEmp.position_id),
        vacation_days_balance: Number(newEmp.vacation_days_balance),
      });
      setMessage("Employee profile created.");
      setNewEmp({
        user_id: "",
        first_name: "",
        last_name: "",
        phone: "",
        department_id: "",
        position_id: "",
        vacation_days_balance: 24,
      });
      loadAll();
    } catch (err) {
      setError(extractErrorMessage(err));
    }
  };

  const handleSetSchedule = async (e) => {
    e.preventDefault();
    setError("");
    setMessage("");
    try {
      await api.post("/api/attendance/schedule", {
        employee_id: Number(schedule.employee_id),
        work_date: schedule.work_date,
        scheduled_hours: Number(schedule.scheduled_hours),
      });
      setMessage("Work schedule updated.");
    } catch (err) {
      setError(extractErrorMessage(err));
    }
  };

  const handleDeleteEmployee = async (id) => {
    setError("");
    try {
      await api.delete(`/api/employees/${id}`);
      loadAll();
    } catch (err) {
      setError(extractErrorMessage(err));
    }
  };

  return (
    <Layout title="Employees Directory & Schedules">
      {error && <div className="alert-error">{error}</div>}
      {message && <div className="alert-success">{message}</div>}

      <div className="grid-2">
        <div className="card">
          <h3>Register Employee Profile</h3>
          <form onSubmit={handleCreateEmployee}>
            <div className="form-grid">
              <div className="form-group">
                <label>User ID</label>
                <input
                  type="number"
                  value={newEmp.user_id}
                  onChange={(e) => setNewEmp({ ...newEmp, user_id: e.target.value })}
                  required
                />
              </div>
              <div className="form-group">
                <label>First Name</label>
                <input
                  value={newEmp.first_name}
                  onChange={(e) => setNewEmp({ ...newEmp, first_name: e.target.value })}
                  required
                />
              </div>
              <div className="form-group">
                <label>Last Name</label>
                <input
                  value={newEmp.last_name}
                  onChange={(e) => setNewEmp({ ...newEmp, last_name: e.target.value })}
                  required
                />
              </div>
              <div className="form-group">
                <label>Phone</label>
                <input
                  value={newEmp.phone}
                  onChange={(e) => setNewEmp({ ...newEmp, phone: e.target.value })}
                />
              </div>
              <div className="form-group">
                <label>Department</label>
                <select
                  value={newEmp.department_id}
                  onChange={(e) => setNewEmp({ ...newEmp, department_id: e.target.value })}
                  required
                >
                  <option value="">Select department</option>
                  {departments.map((d) => (
                    <option key={d.id} value={d.id}>
                      {d.name}
                    </option>
                  ))}
                </select>
              </div>
              <div className="form-group">
                <label>Position</label>
                <select
                  value={newEmp.position_id}
                  onChange={(e) => setNewEmp({ ...newEmp, position_id: e.target.value })}
                  required
                >
                  <option value="">Select position</option>
                  {positions.map((p) => (
                    <option key={p.id} value={p.id}>
                      {p.title}
                    </option>
                  ))}
                </select>
              </div>
            </div>
            <button className="btn" type="submit">
              Create Employee
            </button>
          </form>
        </div>

        <div className="card">
          <h3>Assign Work Schedule</h3>
          <form onSubmit={handleSetSchedule}>
            <div className="form-group">
              <label>Employee</label>
              <select
                value={schedule.employee_id}
                onChange={(e) => setSchedule({ ...schedule, employee_id: e.target.value })}
                required
              >
                <option value="">Select employee</option>
                {employees.map((emp) => (
                  <option key={emp.id} value={emp.id}>
                    {emp.first_name} {emp.last_name}
                  </option>
                ))}
              </select>
            </div>
            <div className="form-grid">
              <div className="form-group">
                <label>Work Date</label>
                <input
                  type="date"
                  value={schedule.work_date}
                  onChange={(e) => setSchedule({ ...schedule, work_date: e.target.value })}
                  required
                />
              </div>
              <div className="form-group">
                <label>Scheduled Hours</label>
                <input
                  type="number"
                  step="0.5"
                  value={schedule.scheduled_hours}
                  onChange={(e) => setSchedule({ ...schedule, scheduled_hours: e.target.value })}
                  required
                />
              </div>
            </div>
            <button className="btn" type="submit">
              Save Schedule
            </button>
          </form>
        </div>
      </div>

      <div className="card">
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 12 }}>
          <h3 style={{ margin: 0 }}>Staff Roster</h3>
          <select
            style={{ width: 220 }}
            value={filterDept}
            onChange={(e) => {
              setFilterDept(e.target.value);
              loadAll(e.target.value);
            }}
          >
            <option value="">All Departments</option>
            {departments.map((d) => (
              <option key={d.id} value={d.id}>
                {d.name}
              </option>
            ))}
          </select>
        </div>

        <table>
          <thead>
            <tr>
              <th>ID</th>
              <th>Full Name</th>
              <th>Department</th>
              <th>Position</th>
              <th>Phone</th>
              <th>Vacation Days</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {employees.map((emp) => (
              <tr key={emp.id}>
                <td>{emp.id}</td>
                <td>
                  {emp.first_name} {emp.last_name}
                </td>
                <td>{emp.department?.name || emp.department_id}</td>
                <td>{emp.position?.title || emp.position_id}</td>
                <td>{emp.phone || "—"}</td>
                <td>{emp.vacation_days_balance}</td>
                <td>
                  <button
                    className="btn btn-sm btn-danger"
                    onClick={() => handleDeleteEmployee(emp.id)}
                  >
                    Delete
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </Layout>
  );
}
