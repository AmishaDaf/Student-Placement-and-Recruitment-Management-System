import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import { getAdminJobEligibility, reviewJobEligibility } from "../services/api.js";

export default function AdminJobEligibility() {
  const { jobId } = useParams();
  const [students, setStudents] = useState([]);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  async function load() {
    try {
      const result = await getAdminJobEligibility(jobId);
      setStudents(result.data.students);
    } catch (requestError) {
      setError(requestError.message);
    }
  }

  useEffect(() => { load(); }, [jobId]);

  async function decide(studentId, status) {
    const reason = window.prompt(status === "rejected" ? "Enter the rejection reason:" : "Enter an approval reason or override note:");
    if (!reason?.trim()) return;
    setError("");
    setSuccess("");
    try {
      await reviewJobEligibility(jobId, studentId, { manual_status: status, manual_reason: reason.trim() });
      setSuccess("Manual eligibility decision saved.");
      await load();
    } catch (requestError) {
      setError(requestError.message);
    }
  }

  return (
    <main className="admin-page">
      <header className="admin-header"><div><p className="eyebrow">Eligibility review</p><h1>Student eligibility</h1></div></header>
      {error && <p className="notice notice-error" role="alert">{error}</p>}
      {success && <p className="notice notice-success" role="status">{success}</p>}
      <section className="admin-panel">
        {students.map((student) => (
          <article className="detail-card eligibility-row" key={student.student_id}>
            <h2>{student.name} · {student.registration_number}</h2>
            <p>{student.email}</p>
            <p><strong>Automatic:</strong> {student.eligibility.automatic_result ? "Eligible" : "Not eligible"} — {student.eligibility.automatic_reasons.join(" ")}</p>
            <p><strong>Final:</strong> {student.eligibility.final_status}</p>
            {student.eligibility.manual_reason && <p><strong>Manual reason:</strong> {student.eligibility.manual_reason}</p>}
            <p><strong>Skills:</strong> {student.technical_skills.join(", ") || "None"}</p>
            <div className="table-actions"><button className="button button-approve" type="button" onClick={() => decide(student.student_id, "approved")}>Approve</button><button className="button button-reject" type="button" onClick={() => decide(student.student_id, "rejected")}>Reject</button></div>
          </article>
        ))}
      </section>
    </main>
  );
}
