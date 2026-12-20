import { useCallback, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { getPendingStudents, updateStudentApproval } from "../services/api.js";

export default function AdminPendingStudents() {
  const [students, setStudents] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [actionError, setActionError] = useState("");
  const [updating, setUpdating] = useState(null);

  const loadStudents = useCallback(async () => {
    setError("");
    try {
      const result = await getPendingStudents();
      setStudents(result.data.students);
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => { loadStudents(); }, [loadStudents]);

  async function updateApproval(studentId, status) {
    setUpdating(studentId);
    setActionError("");
    try {
      await updateStudentApproval(studentId, status);
      await loadStudents();
    } catch (requestError) {
      setActionError(requestError.message);
    } finally {
      setUpdating(null);
    }
  }

  return (
    <main className="admin-page">
      <header className="admin-header">
        <div>
          <p className="eyebrow">Student management</p>
          <h1>Pending registrations</h1>
        </div>
      </header>
      <section className="admin-panel">
        <div className="panel-heading">
          <div>
            <h2>Student applications</h2>
            <p>Review submitted student information and make an approval decision.</p>
          </div>
          <button className="button button-secondary" type="button" onClick={loadStudents} disabled={loading}>Refresh</button>
        </div>
        {error && <p className="notice notice-error" role="alert">{error}</p>}
        {actionError && <p className="notice notice-error" role="alert">{actionError}</p>}
        {loading ? <p className="status-message">Loading registrations…</p> : students.length === 0 && !error ? (
          <p className="empty-state">There are no pending registrations.</p>
        ) : (
          <div className="table-scroll">
            <table className="student-table">
              <thead>
                <tr><th>Student</th><th>Registration number</th><th>Email</th><th>Submitted</th><th>Actions</th></tr>
              </thead>
              <tbody>
                {students.map((student) => (
                  <tr key={student.id}>
                    <td>{student.first_name} {student.last_name}</td>
                    <td>{student.registration_number}</td>
                    <td>{student.email}</td>
                    <td>{new Date(student.created_at).toLocaleDateString()}</td>
                    <td>
                      <div className="table-actions">
                        <Link className="button button-small button-secondary" to={`/admin/students/${student.id}`}>Details</Link>
                        <button className="button button-small button-approve" type="button" disabled={updating === student.id} onClick={() => updateApproval(student.id, "approved")}>{updating === student.id ? "Saving…" : "Approve"}</button>
                        <button className="button button-small button-reject" type="button" disabled={updating === student.id} onClick={() => updateApproval(student.id, "rejected")}>Reject</button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </main>
  );
}
