import React, { useEffect, useState } from "react";
import api, { extractErrorMessage } from "../../api/client";
import Layout from "../../components/layout";

export default function MyPayrollAndDocsPage() {
  const [payrolls, setPayrolls] = useState([]);
  const [documents, setDocuments] = useState([]);
  const [selectedDoc, setSelectedDoc] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    Promise.all([api.get("/api/payroll/me"), api.get("/api/documents/me")])
      .then(([payRes, docRes]) => {
        setPayrolls(payRes.data);
        setDocuments(docRes.data);
      })
      .catch((err) => setError(extractErrorMessage(err)));
  }, []);

  return (
    <Layout title="Payslips & Personal HR Documents">
      {error && <div className="alert-error">{error}</div>}

      <div className="card">
        <h3>Salary Payslips</h3>
        <table>
          <thead>
            <tr>
              <th>Period</th>
              <th>Worked Hours</th>
              <th>Base Amount</th>
              <th>Bonus</th>
              <th>Total Payout</th>
            </tr>
          </thead>
          <tbody>
            {payrolls.length === 0 ? (
              <tr>
                <td colSpan="5" style={{ color: "var(--muted)" }}>
                  No payroll statements available yet.
                </td>
              </tr>
            ) : (
              payrolls.map((p) => (
                <tr key={p.id}>
                  <td>
                    {p.period_year}-{String(p.period_month).padStart(2, "0")}
                  </td>
                  <td>{p.worked_hours} h</td>
                  <td>${p.base_amount}</td>
                  <td>${p.bonus}</td>
                  <td style={{ fontWeight: 700 }}>${p.total_amount}</td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>

      <div className="card">
        <h3>My Contracts & HR Orders</h3>
        <table>
          <thead>
            <tr>
              <th>Title</th>
              <th>Type</th>
              <th>Issued At</th>
              <th>Action</th>
            </tr>
          </thead>
          <tbody>
            {documents.length === 0 ? (
              <tr>
                <td colSpan="4" style={{ color: "var(--muted)" }}>
                  No HR documents assigned yet.
                </td>
              </tr>
            ) : (
              documents.map((doc) => (
                <tr key={doc.id}>
                  <td>{doc.title}</td>
                  <td>{doc.doc_type}</td>
                  <td>{new Date(doc.created_at).toLocaleDateString()}</td>
                  <td>
                    <button
                      className="btn btn-sm btn-secondary"
                      onClick={() => setSelectedDoc(doc)}
                    >
                      View
                    </button>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>

        {selectedDoc && (
          <div style={{ marginTop: 16 }}>
            <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 8 }}>
              <strong>{selectedDoc.title}</strong>
              <button className="btn btn-sm" onClick={() => setSelectedDoc(null)}>
                Close
              </button>
            </div>
            <div className="doc-preview">{selectedDoc.content}</div>
          </div>
        )}
      </div>
    </Layout>
  );
}
