import { useCallback, useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { getStudentDetails, updateStudentApproval } from "../services/api.js";

function ListValue({ items }) {
  return items?.length ? items.join(", ") : "Not provided";
}

export default function AdminStudentDetails() {
  const { studentId } = useParams();
  const [student, setStudent] = useState(null);
  const [loading, setLoading] = useState(true);
  const [updating, setUpdating] = useState(false);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  const loadStudent = useCallback(async () => {
    setError("");
    try {
      const result = await getStudentDetails(studentId);
      setStudent(result.data.student);
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setLoading(false);
    }
  }, [studentId]);

  useEffect(() => { loadStudent(); }, [loadStudent]);

  async function decide(status) {
    setUpdating(true);
    setError("");
    setMessage("");
    try {
      const result = await updateStudentApproval(studentId, status);
      setMessage(result.message);
      await loadStudent();
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setUpdating(false);
    }
  }

  if (loading) return <main className="admin-page"><p className="status-message">Loading student details…</p></main>;
  if (error && !student) return <main className="admin-page"><Link to="/admin/students">← Pending registrations</Link><p className="notice notice-error" role="alert">{error}</p></main>;
  if (!student) return null;

  return (
    <main className="admin-page">
      <Link className="back-link" to="/admin/students">← Pending registrations</Link>
      <header className="detail-header">
        <div>
          <p className="eyebrow">Student registration</p>
          <h1>{student.first_name} {student.last_name}</h1>
          <p className="detail-subtitle">{student.registration_number} · <span className={`status-pill status-${student.approval_status}`}>{student.approval_status}</span></p>
        </div>
        {student.approval_status === "pending" && (
          <div className="detail-actions">
            <button className="button button-approve" type="button" disabled={updating} onClick={() => decide("approved")}>{updating ? "Saving…" : "Approve registration"}</button>
            <button className="button button-reject" type="button" disabled={updating} onClick={() => decide("rejected")}>Reject</button>
          </div>
        )}
      </header>
      {message && <p className="notice notice-success" role="status">{message}</p>}
      {error && <p className="notice notice-error" role="alert">{error}</p>}
      <section className="detail-card">
        <h2>Personal information</h2>
        <dl className="detail-grid">
          <div><dt>Email</dt><dd>{student.email}</dd></div>
          <div><dt>Contact number</dt><dd>{student.contact_number}</dd></div>
          <div><dt>Date of birth</dt><dd>{student.date_of_birth}</dd></div>
          <div><dt>Location</dt><dd>{student.location}</dd></div>
          <div><dt>Experience</dt><dd>{student.experience_type}</dd></div>
        </dl>
      </section>
      <section className="detail-card">
        <h2>Education</h2>
        {student.education?.map((record) => (
          <article className="education-summary" key={record.id}>
            <h3>{record.category} · {record.qualification_details || "Qualification"}</h3>
            <dl className="detail-grid">
              <div><dt>Institution</dt><dd>{record.institution}</dd></div>
              <div><dt>Board / university</dt><dd>{record.board_university}</dd></div>
              <div><dt>Passing year</dt><dd>{record.passing_year}</dd></div>
              <div><dt>Percentage</dt><dd>{record.percentage ?? "—"}</dd></div>
              <div><dt>CGPA</dt><dd>{record.cgpa ?? "—"}</dd></div>
            </dl>
          </article>
        ))}
      </section>
      <section className="detail-card">
        <h2>Skills and preferences</h2>
        <dl className="detail-grid">
          <div><dt>Technical skills</dt><dd><ListValue items={student.technical_skills} /></dd></div>
          <div><dt>Soft skills</dt><dd><ListValue items={student.soft_skills} /></dd></div>
          <div><dt>Hobbies</dt><dd><ListValue items={student.hobbies} /></dd></div>
          <div><dt>Interests</dt><dd><ListValue items={student.interests} /></dd></div>
          <div><dt>Preferred job positions</dt><dd><ListValue items={student.preferred_job_positions} /></dd></div>
          <div><dt>Preferred job locations</dt><dd><ListValue items={student.preferred_job_locations} /></dd></div>
        </dl>
      </section>
    </main>
  );
}
