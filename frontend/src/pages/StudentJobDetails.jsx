import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import StudentNavigation from "../components/StudentNavigation.jsx";
import { applyForJob, getStudentJob } from "../services/api.js";

export default function StudentJobDetails() {
  const { jobId } = useParams();
  const [details, setDetails] = useState(null);
  const [form, setForm] = useState({
    candidate_type: "fresher",
    willing_to_relocate: false,
    worked_technologies: "",
    work_experience_details: "",
    additional_information: "",
  });
  const [showApply, setShowApply] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const [loading, setLoading] = useState(true);

  async function load() {
    setLoading(true);
    try {
      const result = await getStudentJob(jobId);
      setDetails(result.data);
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => { load(); }, [jobId]);

  function update(event) {
    const { name, value, type, checked } = event.target;
    setForm((current) => ({ ...current, [name]: type === "checkbox" ? checked : value }));
  }

  async function submit(event) {
    event.preventDefault();
    setError("");
    setSuccess("");
    try {
      await applyForJob(jobId, {
        ...form,
        worked_technologies: form.worked_technologies.split(",").map((item) => item.trim()).filter(Boolean),
        willing_to_relocate: Boolean(form.willing_to_relocate),
      });
      setSuccess("Application submitted successfully.");
      setShowApply(false);
      await load();
    } catch (requestError) {
      setError(requestError.message);
    }
  }

  if (loading) {
    return (
      <main className="student-layout">
        <StudentNavigation />
        <div className="student-content"><p className="status-message">Loading job…</p></div>
      </main>
    );
  }
  if (!details) {
    return (
      <main className="student-layout">
        <StudentNavigation />
        <div className="student-content">
          <p className="notice notice-error" role="alert">{error}</p>
        </div>
      </main>
    );
  }

  const { job, eligibility, already_applied } = details;
  const canApply = eligibility.final_result && !already_applied;

  return (
    <main className="student-layout">
      <StudentNavigation />
      <div className="student-content">
        <Link className="back-link" to="/student/jobs">← Job openings</Link>
        {error && <p className="notice notice-error" role="alert">{error}</p>}
        {success && <p className="notice notice-success" role="status">{success}</p>}
        <header className="detail-header"><div><p className="eyebrow">{job.company_name}</p><h1>{job.job_title}</h1><p className="detail-subtitle">{job.job_location} · {job.employment_type}</p></div></header>
        <section className="detail-card">
          <h2>Job information</h2>
          <dl className="detail-grid">
            <div><dt>Vacancies</dt><dd>{job.vacancies}</dd></div><div><dt>Salary</dt><dd>{job.salary_package || "Not specified"}</dd></div>
            <div><dt>Industry</dt><dd>{job.industry || "Not specified"}</dd></div><div><dt>Department</dt><dd>{job.department || "Not specified"}</dd></div>
            <div><dt>Deadline</dt><dd>{new Date(job.application_deadline).toLocaleString()}</dd></div><div><dt>Experience required</dt><dd>{job.experience_required ? "Yes" : "No"}</dd></div>
          </dl>
          <h3>Description</h3><p>{job.job_description}</p>
          {job.job_responsibilities && <><h3>Responsibilities</h3><p>{job.job_responsibilities}</p></>}
        </section>
        <section className={`detail-card eligibility-card ${eligibility.final_result ? "eligible" : "ineligible"}`}>
          <h2>Eligibility status: {eligibility.final_result ? "Eligible" : "Not eligible"}</h2>
          <p>{eligibility.explanation}</p>
          {eligibility.manual_status && <p><strong>Manual decision:</strong> {eligibility.manual_status} — {eligibility.manual_reason}</p>}
        </section>
        <button className="button button-primary" type="button" disabled={!canApply} onClick={() => setShowApply(true)}>
          {already_applied ? "Already applied" : eligibility.final_result ? "Apply now" : "Not eligible"}
        </button>
        {showApply && (
          <form className="detail-card profile-form" onSubmit={submit}>
            <h2>Job application</h2>
            <div className="form-grid">
              <label className="form-field"><span>Candidate type</span><select name="candidate_type" value={form.candidate_type} onChange={update}><option value="fresher">Fresher</option><option value="experienced">Experienced</option></select></label>
              <label className="form-field checkbox-field"><span><input name="willing_to_relocate" type="checkbox" checked={form.willing_to_relocate} onChange={update} /> I am willing to relocate</span></label>
              <label className="form-field"><span>Technologies worked on</span><input name="worked_technologies" value={form.worked_technologies} onChange={update} required /></label>
              {form.candidate_type === "experienced" && <label className="form-field"><span>Relevant work experience</span><textarea name="work_experience_details" value={form.work_experience_details} onChange={update} required /></label>}
              <label className="form-field"><span>Additional information</span><textarea name="additional_information" value={form.additional_information} onChange={update} /></label>
            </div>
            <button className="button button-primary" type="submit">Submit application</button>
          </form>
        )}
      </div>
    </main>
  );
}
