import React, { useEffect, useState } from "react";
import api, { extractErrorMessage } from "../../api/client";
import Layout from "../../components/layout";

export default function DocumentsPage() {
  const [employees, setEmployees] = useState([]);
  const [documents, setDocuments] = useState([]);
  const [employeeId, setEmployeeId] = useState("");
  const [docType, setDocType] = useState("contract");
  const [extraDetails, setExtraDetails] = useState("");
  const [previewDoc, setPreviewDoc] = useState(null);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  const loadData = async () => {
    try {
      const [empRes, docRes] = await Promise.all([
        api.get("/api/employees"),
        api.get("/api/documents"),
      ]);
      setEmployees(empRes.data);
      setDocuments(docRes.data);
    } catch (err) {
      setError(extractErrorMessage(err));
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const handleGenerate = async (e) => {
    e.preventDefault();
    setError("");
    setMessage("");
    try {
      const { data } = await api.post("/api/documents/generate", {
        employee_id: Number(employeeId),
        doc_type: docType,
        extra_details: extraDetails || null,
      });
      setMessage("Document generated via Factory Method.");
      setPreviewDoc(data);
      setExtraDetails("");
      loadData();
    } catch (err) {
      setError(extractErrorMessage(err));
    }
  };

  return (
    <Layout title="HR Documents Generator (Factory Method)">
      {error && <div className="alert-error">{error}</div>}
      {message && <div className="alert-success">{message}</div>}

      <div className="card">
        <h3>Generate Contract or HR Order</h3>
        <form onSubmit={handleGenerate}>
          <div className="form-grid">
            <div className="form-group">
              <label>Employee</label>
              <select
                value={employeeId}
                onChange={(e) => setEmployeeId(e.target.value)}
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
            <div className="form-group">
              <label>Document Type</label>
              <select value={docType} onChange={(e) => setDocType(e.target.value)}>
                <option value="contract">Employment Contract</option>
                <option value="hiring_order">Hiring Order</option>
                <option value="vacation_order">Vacation Order</option>
                <option value="business_trip_order">Business Trip Order</option>
              </select>
            </div>
            <div className="form-group">
              <label>Additional Clauses / Notes</label>
              <input
                value={extraDetails}
                onChange={(e) => setExtraDetails(e.target.value)}
                placeholder="Optional order details..."
              />
            </div>
          </div>
          <button className="btn" type="submit">
            Generate Document
          </button>
        </form>
      </div>

      {previewDoc && (
        <div className="card">
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 10 }}>
            <h3 style={{ margin: 0 }}>{previewDoc.title}</h3>
            <button className="btn btn-sm btn-secondary" onClick={() => setPreviewDoc(null)}>
              Close Preview
            </button>
          </div>
          <div className="doc-preview">{previewDoc.content}</div>
        </div>
      )}

      <div className="card">
        <h3>Generated Documents Registry</h3>
        <table>
          <thead>
            <tr>
              <th>ID</th>
              <th>Employee ID</th>
              <th>Type</th>
              <th>Title</th>
              <th>Created At</th>
              <th>Action</th>
            </tr>
          </thead>
          <tbody>
            {documents.map((doc) => (
              <tr key={doc.id}>
                <td>#{doc.id}</td>
                <td>{doc.employee_id}</td>
                <td>{doc.doc_type}</td>
                <td>{doc.title}</td>
                <td>{new Date(doc.created_at).toLocaleString()}</td>
                <td>
                  <button className="btn btn-sm" onClick={() => setPreviewDoc(doc)}>
                    Preview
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
