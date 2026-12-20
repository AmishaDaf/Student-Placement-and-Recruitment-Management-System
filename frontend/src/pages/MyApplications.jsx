import { useEffect, useState } from "react";
import StudentNavigation from "../components/StudentNavigation.jsx";
import { getStudentApplications, getStudentApplicationTracking } from "../services/api.js";

export default function MyApplications() {
  const [applications, setApplications] = useState([]);
  const [filter, setFilter] = useState("All");
  const [details, setDetails] = useState(null);
  const [error, setError] = useState("");

  async function load() {
    try {
      const result = await getStudentApplications();
      setApplications(result.data.applications);
    } catch (requestError) {
      setError(requestError.message);
    }
  }

  useEffect(() => { load(); }, []);

  async function view(applicationId) {
    setError("");
    try {
      const result = await getStudentApplicationTracking(applicationId);
      setDetails(result.data);
    } catch (requestError) {
      setError(requestError.message);
    }
  }

  const filtered = filter === "All"
    ? applications
    : applications.filter((application) => application.status === filter);

  return (
    <main className="student-layout">
      <StudentNavigation />
      <div className="student-content">
        <header className="profile-heading"><div><p className="eyebrow">Application tracking</p><h1>My applications</h1></div></header>
        {error && <p className="notice notice-error" role="alert">{error}</p>}
        <div className="filter-row">
          {["All", "Pending", "Reviewing", "Selected", "Rejected"].map((status) => (
            <button className={filter === status ? "filter-button active" : "filter-button"} type="button" key={status} onClick={() => setFilter(status)}>{status}</button>
          ))}
        </div>
        {filtered.length === 0 ? <p className="status-message">No applications match this filter.</p> : (
          <section className="job-grid">
            {filtered.map((application) => (
              <article className="job-card" key={application.id}>
                <p className="job-company">{application.job.company_name}</p>
                <h2>{application.job.job_title}</h2>
                <p>Submitted {new Date(application.submitted_at).toLocaleDateString()}</p>
                <p><span className={`status-pill status-${application.status.toLowerCase()}`}>{application.status}</span></p>
                {application.admin_remarks && <p><strong>Feedback:</strong> {application.admin_remarks}</p>}
                <button className="button button-secondary" type="button" onClick={() => view(application.id)}>View details</button>
              </article>
            ))}
          </section>
        )}
        {details && (
          <section className="detail-card" role="dialog" aria-label="Application details">
            <button className="text-button remove-button" type="button" onClick={() => setDetails(null)}>Close</button>
            <h2>{details.application.job.job_title} at {details.application.job.company_name}</h2>
            <p><strong>Current status:</strong> {details.application.status}</p>
            <p>{details.latest_status_message}</p>
            <p><strong>Eligibility:</strong> {details.application.eligibility.final_status}</p>
            <p>{details.application.eligibility.explanation}</p>
            {details.application.admin_remarks && <p><strong>Admin feedback:</strong> {details.application.admin_remarks}</p>}
            <h3>Status history</h3>
            <ul>{details.application.status_history.map((item) => <li key={item.id}>{item.status} — {new Date(item.changed_at).toLocaleString()} {item.remarks ? `: ${item.remarks}` : ""}</li>)}</ul>
          </section>
        )}
      </div>
    </main>
  );
}
