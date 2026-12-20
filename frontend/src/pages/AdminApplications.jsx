import { useEffect, useState } from "react";
import { getAdminApplications, getAdminApplicationResumeUrl, updateAdminApplicationStatus } from "../services/api.js";

export default function AdminApplications() {
  const [applications, setApplications] = useState([]);
  const [filters, setFilters] = useState({ search: "", company: "", status: "", job_id: "" });
  const [selected, setSelected] = useState(null);
  const [remarks, setRemarks] = useState("");
  const [status, setStatus] = useState("Pending");
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  async function load(nextFilters = filters) {
    setError("");
    try {
      const result = await getAdminApplications(nextFilters);
      setApplications(result.data.applications);
    } catch (requestError) {
      setError(requestError.message);
    }
  }

  useEffect(() => { load(); }, []);

  function updateFilter(event) {
    setFilters((current) => ({ ...current, [event.target.name]: event.target.value }));
  }

  async function submitFilters(event) {
    event.preventDefault();
    await load(filters);
  }

  function choose(application) {
    setSelected(application);
    setStatus(application.status);
    setRemarks(application.admin_remarks || "");
  }

  async function submitStatus(event) {
    event.preventDefault();
    if (!selected) return;
    setError("");
    setSuccess("");
    try {
      const result = await updateAdminApplicationStatus(selected.id, { status, remarks });
      setSelected(result.data.application);
      setSuccess("Application status and feedback updated.");
      await load();
    } catch (requestError) {
      setError(requestError.message);
    }
  }

  return (
    <main className="admin-page">
      <header className="admin-header"><div><p className="eyebrow">Application management</p><h1>Student applications</h1></div></header>
      {error && <p className="notice notice-error" role="alert">{error}</p>}
      {success && <p className="notice notice-success" role="status">{success}</p>}
      <form className="admin-panel application-filters" onSubmit={submitFilters}>
        <input name="search" value={filters.search} onChange={updateFilter} placeholder="Student or registration number" />
        <input name="company" value={filters.company} onChange={updateFilter} placeholder="Company" />
        <input name="job_id" value={filters.job_id} onChange={updateFilter} placeholder="Job ID" />
        <select name="status" value={filters.status} onChange={updateFilter}><option value="">All statuses</option>{["Pending","Reviewing","Selected","Rejected"].map((item) => <option key={item}>{item}</option>)}</select>
        <button className="button button-primary" type="submit">Apply filters</button>
      </form>
      <section className="admin-panel">
        {applications.length === 0 ? <p className="empty-state">No applications found.</p> : (
          <div className="table-scroll">
            <table className="student-table">
              <thead><tr><th>Student</th><th>Registration</th><th>Company</th><th>Job</th><th>Submitted</th><th>Status</th><th>Actions</th></tr></thead>
              <tbody>{applications.map((application) => (
                <tr key={application.id}>
                  <td>{application.student.name}</td><td>{application.student.registration_number}</td>
                  <td>{application.job.company_name}</td><td>{application.job.job_title}</td>
                  <td>{new Date(application.submitted_at).toLocaleDateString()}</td>
                  <td><span className={`status-pill status-${application.status.toLowerCase()} ${application.status === "Selected" ? "status-approved" : application.status === "Rejected" ? "status-rejected" : ""}`}>{application.status}</span></td>
                  <td><div className="table-actions"><button className="button button-small button-secondary" type="button" onClick={() => choose(application)}>View details</button></div></td>
                </tr>
              ))}</tbody>
            </table>
          </div>
        )}
      </section>
      {selected && (
        <section className="detail-card application-detail">
          <button className="text-button remove-button" type="button" onClick={() => setSelected(null)}>Close</button>
          <h2>{selected.student.name} · {selected.job.job_title}</h2>
          <dl className="detail-grid">
            <div><dt>Registration</dt><dd>{selected.student.registration_number}</dd></div>
            <div><dt>Eligibility</dt><dd>{selected.eligibility.final_status}</dd></div>
            <div><dt>Candidate type</dt><dd>{selected.candidate_type}</dd></div>
            <div><dt>Willing to relocate</dt><dd>{selected.willing_to_relocate ? "Yes" : "No"}</dd></div>
            <div><dt>Worked technologies</dt><dd>{selected.worked_technologies.join(", ") || "None"}</dd></div>
            <div><dt>Work experience</dt><dd>{selected.work_experience_details || "None"}</dd></div>
          </dl>
          {selected.student.resume && <a className="button button-secondary" href={getAdminApplicationResumeUrl(selected.id)}>View / download resume</a>}
          <form className="status-form" onSubmit={submitStatus}>
            <label className="form-field"><span>Status</span><select value={status} onChange={(event) => setStatus(event.target.value)}>{["Pending","Reviewing","Selected","Rejected"].map((item) => <option key={item}>{item}</option>)}</select></label>
            <label className="form-field"><span>Admin remarks / feedback</span><textarea value={remarks} onChange={(event) => setRemarks(event.target.value)} maxLength={5000} /></label>
            <button className="button button-primary" type="submit">Save status</button>
          </form>
          <h3>Status history</h3>
          <ul>{selected.status_history.map((item) => <li key={item.id}>{item.status} — {new Date(item.changed_at).toLocaleString()} {item.remarks ? `: ${item.remarks}` : ""}</li>)}</ul>
        </section>
      )}
    </main>
  );
}
