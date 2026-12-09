import React, { useEffect, useState } from "react";
import api, { extractErrorMessage } from "../../api/client";
import Layout from "../../components/layout";

export default function RecruitmentPage() {
  const [vacancies, setVacancies] = useState([]);
  const [selectedVacancyId, setSelectedVacancyId] = useState("");
  const [candidates, setCandidates] = useState([]);
  const [departments, setDepartments] = useState([]);
  const [positions, setPositions] = useState([]);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  const [vacancyForm, setVacancyForm] = useState({
    title: "",
    department_id: "",
    position_id: "",
    description: "",
  });

  const [candidateForm, setCandidateForm] = useState({
    full_name: "",
    email: "",
    phone: "",
    notes: "",
  });

  const selectVacancy = async (vacancyId) => {
    if (!vacancyId) {
      setSelectedVacancyId("");
      setCandidates([]);
      return;
    }
    const numericId = Number(vacancyId);
    setSelectedVacancyId(numericId);
    try {
      const { data } = await api.get(`/api/recruitment/vacancies/${numericId}/candidates`);
      setCandidates(data);
    } catch (err) {
      setError(extractErrorMessage(err));
    }
  };

  const loadVacancies = async () => {
    try {
      const [vacRes, deptRes, posRes] = await Promise.all([
        api.get("/api/recruitment/vacancies"),
        api.get("/api/admin/departments"),
        api.get("/api/admin/positions"),
      ]);
      setVacancies(vacRes.data);
      setDepartments(deptRes.data);
      setPositions(posRes.data);
      if (vacRes.data.length > 0 && !selectedVacancyId) {
        const defaultVacancy = vacRes.data.find((v) => v.is_open) || vacRes.data[0];
        selectVacancy(defaultVacancy.id);
      }
    } catch (err) {
      setError(extractErrorMessage(err));
    }
  };

  useEffect(() => {
    loadVacancies();
  }, []);

  const handleCreateVacancy = async (e) => {
    e.preventDefault();
    setError("");
    setMessage("");
    try {
      const { data } = await api.post("/api/recruitment/vacancies", {
        ...vacancyForm,
        department_id: Number(vacancyForm.department_id),
        position_id: Number(vacancyForm.position_id),
        is_open: true,
      });
      setMessage("Vacancy published.");
      setVacancyForm({ title: "", department_id: "", position_id: "", description: "" });
      await loadVacancies();
      selectVacancy(data.id);
    } catch (err) {
      setError(extractErrorMessage(err));
    }
  };

  const handleAddCandidate = async (e) => {
    e.preventDefault();
    if (!selectedVacancyId) return;
    setError("");
    setMessage("");
    try {
      await api.post("/api/recruitment/candidates", {
        ...candidateForm,
        vacancy_id: Number(selectedVacancyId),
      });
      setMessage("Candidate added to pipeline.");
      setCandidateForm({ full_name: "", email: "", phone: "", notes: "" });
      selectVacancy(selectedVacancyId);
    } catch (err) {
      setError(extractErrorMessage(err));
    }
  };

  const handleCandidateStage = async (candidateId, action) => {
    setError("");
    try {
      await api.post(`/api/recruitment/candidates/${candidateId}/${action}`);
      selectVacancy(selectedVacancyId);
    } catch (err) {
      setError(extractErrorMessage(err));
    }
  };

  return (
    <Layout title="Recruitment & Hiring Pipeline (State Pattern)">
      {error && <div className="alert-error">{error}</div>}
      {message && <div className="alert-success">{message}</div>}

      <div className="grid-2">
        <div className="card">
          <h3>Open New Vacancy</h3>
          <form onSubmit={handleCreateVacancy}>
            <div className="form-group">
              <label>Vacancy Title</label>
              <input
                value={vacancyForm.title}
                onChange={(e) => setVacancyForm({ ...vacancyForm, title: e.target.value })}
                required
              />
            </div>
            <div className="form-grid">
              <div className="form-group">
                <label>Department</label>
                <select
                  value={vacancyForm.department_id}
                  onChange={(e) => setVacancyForm({ ...vacancyForm, department_id: e.target.value })}
                  required
                >
                  <option value="">Select</option>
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
                  value={vacancyForm.position_id}
                  onChange={(e) => setVacancyForm({ ...vacancyForm, position_id: e.target.value })}
                  required
                >
                  <option value="">Select</option>
                  {positions.map((p) => (
                    <option key={p.id} value={p.id}>
                      {p.title}
                    </option>
                  ))}
                </select>
              </div>
            </div>
            <div className="form-group">
              <label>Description</label>
              <textarea
                rows="2"
                value={vacancyForm.description}
                onChange={(e) => setVacancyForm({ ...vacancyForm, description: e.target.value })}
                required
              />
            </div>
            <button className="btn" type="submit">
              Create Vacancy
            </button>
          </form>
        </div>

        <div className="card">
          <h3>Add Candidate</h3>
          <form onSubmit={handleAddCandidate}>
            <div className="form-group">
              <label>Target Vacancy</label>
              <select
                value={selectedVacancyId}
                onChange={(e) => selectVacancy(e.target.value)}
                required
              >
                <option value="">Select vacancy</option>
                {vacancies.map((v) => (
                  <option key={v.id} value={v.id} disabled={!v.is_open}>
                    {v.title} {!v.is_open ? "(Closed)" : ""}
                  </option>
                ))}
              </select>
            </div>
            <div className="form-grid">
              <div className="form-group">
                <label>Full Name</label>
                <input
                  value={candidateForm.full_name}
                  onChange={(e) => setCandidateForm({ ...candidateForm, full_name: e.target.value })}
                  required
                />
              </div>
              <div className="form-group">
                <label>Email</label>
                <input
                  type="email"
                  value={candidateForm.email}
                  onChange={(e) => setCandidateForm({ ...candidateForm, email: e.target.value })}
                  required
                />
              </div>
              <div className="form-group">
                <label>Phone</label>
                <input
                  value={candidateForm.phone}
                  onChange={(e) => setCandidateForm({ ...candidateForm, phone: e.target.value })}
                />
              </div>
              <div className="form-group">
                <label>Notes</label>
                <input
                  value={candidateForm.notes}
                  onChange={(e) => setCandidateForm({ ...candidateForm, notes: e.target.value })}
                />
              </div>
            </div>
            <button className="btn" type="submit" disabled={!selectedVacancyId}>
              Add Candidate
            </button>
          </form>
        </div>
      </div>

      <div className="card">
        <h3>Vacancies</h3>
        <table>
          <thead>
            <tr>
              <th>Title</th>
              <th>Description</th>
              <th>Status</th>
              <th>Candidates</th>
            </tr>
          </thead>
          <tbody>
            {vacancies.map((v) => (
              <tr
                key={v.id}
                style={{
                  background: v.id === Number(selectedVacancyId) ? "#eff6ff" : "transparent",
                }}
              >
                <td style={{ fontWeight: 600 }}>{v.title}</td>
                <td>{v.description}</td>
                <td>
                  <span className={`badge ${v.is_open ? "badge-open" : "badge-closed"}`}>
                    {v.is_open ? "Open" : "Closed"}
                  </span>
                </td>
                <td>
                  <button className="btn btn-sm" onClick={() => selectVacancy(v.id)}>
                    Manage Candidates
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {selectedVacancyId && (
        <div className="card">
          <h3>Candidates for Vacancy #{selectedVacancyId}</h3>
          <table>
            <thead>
              <tr>
                <th>Name</th>
                <th>Email</th>
                <th>Phone</th>
                <th>Stage</th>
                <th>Transitions</th>
              </tr>
            </thead>
            <tbody>
              {candidates.length === 0 ? (
                <tr>
                  <td colSpan="5" style={{ color: "var(--muted)" }}>
                    No candidates for this vacancy yet.
                  </td>
                </tr>
              ) : (
                candidates.map((c) => {
                  const locked = c.stage === "hired" || c.stage === "rejected";
                  return (
                    <tr key={c.id}>
                      <td>{c.full_name}</td>
                      <td>{c.email}</td>
                      <td>{c.phone || "—"}</td>
                      <td>
                        <span className={`badge badge-${c.stage}`}>{c.stage}</span>
                      </td>
                      <td>
                        {!locked ? (
                          <div className="btn-group">
                            <button
                              className="btn btn-sm btn-success"
                              onClick={() => handleCandidateStage(c.id, "advance")}
                            >
                              Advance Stage
                            </button>
                            <button
                              className="btn btn-sm btn-danger"
                              onClick={() => handleCandidateStage(c.id, "reject")}
                            >
                              Reject
                            </button>
                          </div>
                        ) : (
                          <span style={{ color: "var(--muted)", fontSize: "0.85rem" }}>Final stage</span>
                        )}
                      </td>
                    </tr>
                  );
                })
              )}
            </tbody>
          </table>
        </div>
      )}
    </Layout>
  );
}
