import React, { useEffect, useState } from "react";
import api, { extractErrorMessage } from "../../api/client";
import Layout from "../../components/layout";

export default function PayrollAndReportsPage() {
  const now = new Date();
  const [employees, setEmployees] = useState([]);
  const [departments, setDepartments] = useState([]);
  const [headcountReport, setHeadcountReport] = useState(null);
  const [payrollReport, setPayrollReport] = useState(null);
  const [leavesReport, setLeavesReport] = useState(null);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  const [payrollForm, setPayrollForm] = useState({
    employee_id: "",
    period_year: now.getFullYear(),
    period_month: now.getMonth() + 1,
    bonus: "0.00",
  });

  const [reportDeptFilter, setReportDeptFilter] = useState("");

  const loadReports = async (deptId = reportDeptFilter) => {
    try {
      const deptQuery = deptId ? `?department_id=${deptId}` : "";
      const [hcRes, payRes, lvRes] = await Promise.all([
        api.get(`/api/reports/headcount${deptQuery}`),
        api.get(`/api/reports/payroll${deptQuery}`),
        api.get(`/api/reports/leaves${deptQuery}`),
      ]);
      setHeadcountReport(hcRes.data);
      setPayrollReport(payRes.data);
      setLeavesReport(lvRes.data);
    } catch (err) {
      setError(extractErrorMessage(err));
    }
  };

  useEffect(() => {
    Promise.all([api.get("/api/employees"), api.get("/api/admin/departments")])
      .then(([empRes, deptRes]) => {
        setEmployees(empRes.data);
        setDepartments(deptRes.data);
      })
      .catch((err) => setError(extractErrorMessage(err)));
    loadReports();
  }, []);

  const handleRunPayroll = async (e) => {
    e.preventDefault();
    setError("");
    setMessage("");
    try {
      const { data } = await api.post("/api/payroll/calculate", {
        employee_id: Number(payrollForm.employee_id),
        period_year: Number(payrollForm.period_year),
        period_month: Number(payrollForm.period_month),
        bonus: Number(payrollForm.bonus),
      });
      setMessage(`Payroll calculated: $${data.total_amount} (worked ${data.worked_hours}h).`);
      loadReports();
    } catch (err) {
      setError(extractErrorMessage(err));
    }
  };

  return (
    <Layout title="Payroll & Analytical Reports (Strategy & Builder)">
      {error && <div className="alert-error">{error}</div>}
      {message && <div className="alert-success">{message}</div>}

      <div className="card">
        <h3>Calculate Monthly Payroll (Strategy Pattern)</h3>
        <form onSubmit={handleRunPayroll}>
          <div className="form-grid">
            <div className="form-group">
              <label>Employee</label>
              <select
                value={payrollForm.employee_id}
                onChange={(e) => setPayrollForm({ ...payrollForm, employee_id: e.target.value })}
                required
              >
                <option value="">Select employee</option>
                {employees.map((emp) => (
                  <option key={emp.id} value={emp.id}>
                    {emp.first_name} {emp.last_name} ({emp.position?.salary_type})
                  </option>
                ))}
              </select>
            </div>
            <div className="form-group">
              <label>Year</label>
              <input
                type="number"
                value={payrollForm.period_year}
                onChange={(e) => setPayrollForm({ ...payrollForm, period_year: e.target.value })}
                required
              />
            </div>
            <div className="form-group">
              <label>Month</label>
              <input
                type="number"
                min="1"
                max="12"
                value={payrollForm.period_month}
                onChange={(e) => setPayrollForm({ ...payrollForm, period_month: e.target.value })}
                required
              />
            </div>
            <div className="form-group">
              <label>Bonus ($)</label>
              <input
                type="number"
                step="0.01"
                value={payrollForm.bonus}
                onChange={(e) => setPayrollForm({ ...payrollForm, bonus: e.target.value })}
              />
            </div>
          </div>
          <button className="btn" type="submit">
            Run Payroll Calculation
          </button>
        </form>
      </div>

      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 16 }}>
        <h2 style={{ margin: 0, fontSize: "1.2rem" }}>Analytical Reports (Builder Pattern)</h2>
        <select
          style={{ width: 220 }}
          value={reportDeptFilter}
          onChange={(e) => {
            setReportDeptFilter(e.target.value);
            loadReports(e.target.value);
          }}
        >
          <option value="">Filter: All Departments</option>
          {departments.map((d) => (
            <option key={d.id} value={d.id}>
              {d.name}
            </option>
          ))}
        </select>
      </div>

      <div className="grid-3">
        <div className="card">
          <div className="stat-label">Report 1: Total Headcount</div>
          <div className="stat-value">{headcountReport?.total_employees ?? 0}</div>
        </div>
        <div className="card">
          <div className="stat-label">Report 2: Total Payroll Costs</div>
          <div className="stat-value">${payrollReport?.grand_total ?? "0.00"}</div>
        </div>
        <div className="card">
          <div className="stat-label">Report 3: Leave & Sick Requests</div>
          <div className="stat-value">{leavesReport?.total_requests ?? 0}</div>
        </div>
      </div>

      <div className="grid-2">
        <div className="card">
          <h3>1. Employees by Department</h3>
          {headcountReport?.items.map((item) => {
            const pct = headcountReport.total_employees
              ? Math.round((item.employee_count / headcountReport.total_employees) * 100)
              : 0;
            return (
              <div key={item.department_id} style={{ marginBottom: 12 }}>
                <div style={{ display: "flex", justifyContent: "space-between", fontSize: "0.9rem" }}>
                  <span>{item.department_name}</span>
                  <strong>{item.employee_count} staff</strong>
                </div>
                <div className="bar-track">
                  <div className="bar-fill" style={{ width: `${pct}%` }} />
                </div>
              </div>
            );
          })}
        </div>

        <div className="card">
          <h3>2. Payroll Costs by Department</h3>
          <table>
            <thead>
              <tr>
                <th>Department</th>
                <th>Paid Staff</th>
                <th>Total Cost</th>
              </tr>
            </thead>
            <tbody>
              {payrollReport?.items.map((item) => (
                <tr key={item.department_id}>
                  <td>{item.department_name}</td>
                  <td>{item.employees_paid}</td>
                  <td>${item.total_payroll_cost}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      <div className="card">
        <h3>3. Leaves, Sick Leaves & Business Trips Analytics</h3>
        <table>
          <thead>
            <tr>
              <th>Category</th>
              <th>Requests Count</th>
              <th>Total Days</th>
            </tr>
          </thead>
          <tbody>
            {leavesReport?.items.map((item) => (
              <tr key={item.leave_type}>
                <td>{item.leave_type.replace("_", " ")}</td>
                <td>{item.requests_count}</td>
                <td>{item.total_days} days</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </Layout>
  );
}
