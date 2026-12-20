import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  createAdminJob,
  deleteAdminJob,
  getAdminJob,
  getAdminJobs,
  updateAdminJob,
  updateAdminJobStatus,
} from "../services/api.js";

const blankJob = {
  company_name: "",
  job_title: "",
  vacancies: 1,
  job_location: "",
  salary_package: "",
  job_description: "",
  job_responsibilities: "",
  required_education: "",
  eligible_branches: "",
  minimum_cgpa: "",
  minimum_percentage: "",
  must_have_skills: "",
  good_to_have_skills: "",
  industry: "",
  department: "",
  job_role: "",
  employment_type: "Full Time",
  experience_required: false,
  application_deadline: "",
  status: "active",
};

function list(value) {
  return value.split(",").map((item) => item.trim()).filter(Boolean);
}

function toLocalDateTime(value) {
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return "";
  const localDate = new Date(date.getTime() - date.getTimezoneOffset() * 60000);
  return localDate.toISOString().slice(0, 16);
}

function toJobForm(job) {
  return {
    ...blankJob,
    ...job,
    vacancies: String(job.vacancies),
    salary_package: job.salary_package ?? "",
    job_responsibilities: job.job_responsibilities ?? "",
    required_education: (job.required_education ?? []).join(", "),
    eligible_branches: (job.eligible_branches ?? []).join(", "),
    must_have_skills: (job.must_have_skills ?? []).join(", "),
    good_to_have_skills: (job.good_to_have_skills ?? []).join(", "),
    minimum_cgpa: job.minimum_cgpa ?? "",
    minimum_percentage: job.minimum_percentage ?? "",
    industry: job.industry ?? "",
    department: job.department ?? "",
    job_role: job.job_role ?? "",
    application_deadline: toLocalDateTime(job.application_deadline),
  };
}

function displayList(items) {
  return items?.length ? items.join(", ") : "Not specified";
}

export default function AdminJobs() {
  const [jobs, setJobs] = useState([]);
  const [form, setForm] = useState(blankJob);
  const [showForm, setShowForm] = useState(false);
  const [editingJobId, setEditingJobId] = useState(null);
  const [selectedJob, setSelectedJob] = useState(null);
  const [loadingDetailsId, setLoadingDetailsId] = useState(null);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  async function load() {
    setError("");
    try {
      const result = await getAdminJobs();
      setJobs(result.data.jobs);
    } catch (requestError) {
      setError(requestError.message);
    }
  }

  useEffect(() => {
    load();
  }, []);

  function update(event) {
    const { name, value, type, checked } = event.target;
    setForm((current) => ({ ...current, [name]: type === "checkbox" ? checked : value }));
  }

  function startNewJob() {
    setEditingJobId(null);
    setForm(blankJob);
    setSelectedJob(null);
    setShowForm(true);
    setError("");
    setSuccess("");
  }

  function closeForm() {
    setShowForm(false);
    setEditingJobId(null);
    setForm(blankJob);
  }

  async function edit(jobId) {
    setError("");
    setSuccess("");
    try {
      const result = await getAdminJob(jobId);
      setEditingJobId(jobId);
      setForm(toJobForm(result.data.job));
      setSelectedJob(null);
      setShowForm(true);
    } catch (requestError) {
      setError(requestError.message);
    }
  }

  async function view(jobId) {
    setError("");
    setLoadingDetailsId(jobId);
    try {
      const result = await getAdminJob(jobId);
      setSelectedJob(result.data.job);
      setShowForm(false);
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setLoadingDetailsId(null);
    }
  }

  async function submit(event) {
    event.preventDefault();
    setError("");
    setSuccess("");

    const payload = {
      ...form,
      vacancies: Number(form.vacancies),
      minimum_cgpa: form.minimum_cgpa === "" ? null : Number(form.minimum_cgpa),
      minimum_percentage:
        form.minimum_percentage === "" ? null : Number(form.minimum_percentage),
      required_education: list(form.required_education),
      eligible_branches: list(form.eligible_branches),
      must_have_skills: list(form.must_have_skills),
      good_to_have_skills: list(form.good_to_have_skills),
    };

    try {
      if (editingJobId) {
        await updateAdminJob(editingJobId, payload);
        setSuccess("Job updated.");
      } else {
        await createAdminJob(payload);
        setSuccess("Job created.");
      }
      closeForm();
      await load();
    } catch (requestError) {
      setError(requestError.message);
    }
  }

  async function toggle(job) {
    setError("");
    setSuccess("");
    try {
      const result = await updateAdminJobStatus(
        job.id,
        job.status === "active" ? "inactive" : "active",
      );
      if (selectedJob?.id === job.id) setSelectedJob(result.data.job);
      setSuccess(`Job ${result.data.job.status === "active" ? "activated" : "deactivated"}.`);
      await load();
    } catch (requestError) {
      setError(requestError.message);
    }
  }

  async function remove(job) {
    if (!window.confirm(`Delete "${job.job_title}"? This cannot be undone.`)) return;
    setError("");
    setSuccess("");
    try {
      await deleteAdminJob(job.id);
      if (selectedJob?.id === job.id) setSelectedJob(null);
      setSuccess("Job deleted.");
      await load();
    } catch (requestError) {
      setError(requestError.message);
    }
  }

  return (
    <main className="admin-page">
      <header className="admin-header">
        <div>
          <p className="eyebrow">Job management</p>
          <h1>Job listings</h1>
        </div>
        <button className="button button-primary" type="button" onClick={startNewJob}>
          Add job
        </button>
      </header>

      {error && <p className="notice notice-error" role="alert">{error}</p>}
      {success && <p className="notice notice-success" role="status">{success}</p>}

      {showForm && (
        <form className="detail-card profile-form job-form" onSubmit={submit}>
          <div className="job-form-heading">
            <h2>{editingJobId ? "Edit job" : "Add job"}</h2>
            <button className="text-button" type="button" onClick={closeForm}>
              Cancel
            </button>
          </div>
          <div className="form-grid">
            {[
              "company_name",
              "job_title",
              "job_location",
              "salary_package",
              "industry",
              "department",
              "job_role",
            ].map((name) => (
              <label className="form-field" key={name}>
                <span>{name.replaceAll("_", " ")}</span>
                <input
                  name={name}
                  value={form[name]}
                  onChange={update}
                  required={["company_name", "job_title", "job_location"].includes(name)}
                />
              </label>
            ))}
            <label className="form-field">
              <span>Vacancies</span>
              <input
                name="vacancies"
                type="number"
                min="1"
                value={form.vacancies}
                onChange={update}
                required
              />
            </label>
            <label className="form-field">
              <span>Employment type</span>
              <select name="employment_type" value={form.employment_type} onChange={update}>
                <option>Full Time</option>
                <option>Part Time</option>
                <option>Internship</option>
                <option>Contract</option>
              </select>
            </label>
            <label className="form-field">
              <span>Application deadline</span>
              <input
                name="application_deadline"
                type="datetime-local"
                value={form.application_deadline}
                onChange={update}
                required
              />
            </label>
            <label className="form-field">
              <span>Minimum CGPA</span>
              <input
                name="minimum_cgpa"
                type="number"
                min="0"
                max="10"
                step="0.01"
                value={form.minimum_cgpa}
                onChange={update}
              />
            </label>
            <label className="form-field">
              <span>Minimum percentage</span>
              <input
                name="minimum_percentage"
                type="number"
                min="0"
                max="100"
                step="0.01"
                value={form.minimum_percentage}
                onChange={update}
              />
            </label>
            {[
              "required_education",
              "eligible_branches",
              "must_have_skills",
              "good_to_have_skills",
            ].map((name) => (
              <label className="form-field" key={name}>
                <span>{name.replaceAll("_", " ")}</span>
                <input
                  name={name}
                  value={form[name]}
                  onChange={update}
                  placeholder="Separate values with commas"
                  required={name === "required_education"}
                />
              </label>
            ))}
            <label className="form-field">
              <span>Job description</span>
              <textarea
                name="job_description"
                value={form.job_description}
                onChange={update}
                required
              />
            </label>
            <label className="form-field">
              <span>Responsibilities</span>
              <textarea
                name="job_responsibilities"
                value={form.job_responsibilities}
                onChange={update}
              />
            </label>
            <label className="form-field checkbox-field">
              <span>
                <input
                  name="experience_required"
                  type="checkbox"
                  checked={form.experience_required}
                  onChange={update}
                />
                Experience required
              </span>
            </label>
          </div>
          <button className="button button-primary" type="submit">
            {editingJobId ? "Save changes" : "Create job"}
          </button>
        </form>
      )}

      <section className="admin-panel job-list-panel">
        <div className="panel-heading">
          <div>
            <h2>All listings</h2>
            <p>View job details, update listings, and manage availability.</p>
          </div>
          <button className="button button-secondary" type="button" onClick={load}>
            Refresh
          </button>
        </div>
        {jobs.length === 0 ? (
          <p className="empty-state">No job listings yet. Add a job to get started.</p>
        ) : (
          <div className="table-scroll">
            <table className="student-table">
              <thead>
                <tr>
                  <th>Company</th>
                  <th>Title</th>
                  <th>Location</th>
                  <th>Deadline</th>
                  <th>Status</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {jobs.map((job) => (
                  <tr key={job.id}>
                    <td>{job.company_name}</td>
                    <td>{job.job_title}</td>
                    <td>{job.job_location}</td>
                    <td>{new Date(job.application_deadline).toLocaleDateString()}</td>
                    <td>
                      <span className={`status-pill status-${job.status}`}>
                        {job.status}
                      </span>
                    </td>
                    <td>
                      <div className="table-actions job-actions">
                        <button
                          className="button button-small button-secondary"
                          type="button"
                          onClick={() => view(job.id)}
                          disabled={loadingDetailsId === job.id}
                        >
                          {loadingDetailsId === job.id ? "Loading..." : "View"}
                        </button>
                        <button
                          className="button button-small button-secondary"
                          type="button"
                          onClick={() => edit(job.id)}
                        >
                          Edit
                        </button>
                        <Link
                          className="button button-small button-secondary"
                          to={`/admin/jobs/${job.id}/eligibility`}
                        >
                          Eligibility
                        </Link>
                        <button
                          className="button button-small"
                          type="button"
                          onClick={() => toggle(job)}
                        >
                          {job.status === "active" ? "Deactivate" : "Activate"}
                        </button>
                        <button
                          className="button button-small button-reject"
                          type="button"
                          onClick={() => remove(job)}
                        >
                          Delete
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>

      {selectedJob && (
        <section className="detail-card job-detail-panel" aria-labelledby="job-detail-title">
          <div className="job-detail-heading">
            <div>
              <p className="eyebrow">Job details</p>
              <h2 id="job-detail-title">{selectedJob.job_title}</h2>
              <p className="detail-subtitle">{selectedJob.company_name}</p>
            </div>
            <div className="job-detail-actions">
              <span className={`status-pill status-${selectedJob.status}`}>
                {selectedJob.status}
              </span>
              <button
                className="text-button"
                type="button"
                onClick={() => setSelectedJob(null)}
              >
                Close
              </button>
            </div>
          </div>
          <dl className="detail-grid">
            <div><dt>Location</dt><dd>{selectedJob.job_location}</dd></div>
            <div><dt>Salary package</dt><dd>{selectedJob.salary_package || "Not specified"}</dd></div>
            <div><dt>Vacancies</dt><dd>{selectedJob.vacancies}</dd></div>
            <div><dt>Employment type</dt><dd>{selectedJob.employment_type}</dd></div>
            <div><dt>Industry</dt><dd>{selectedJob.industry || "Not specified"}</dd></div>
            <div><dt>Department</dt><dd>{selectedJob.department || "Not specified"}</dd></div>
            <div><dt>Job role</dt><dd>{selectedJob.job_role || "Not specified"}</dd></div>
            <div><dt>Experience required</dt><dd>{selectedJob.experience_required ? "Yes" : "No"}</dd></div>
            <div><dt>Application deadline</dt><dd>{new Date(selectedJob.application_deadline).toLocaleString()}</dd></div>
            <div><dt>Minimum CGPA</dt><dd>{selectedJob.minimum_cgpa ?? "Not specified"}</dd></div>
            <div><dt>Minimum percentage</dt><dd>{selectedJob.minimum_percentage ?? "Not specified"}</dd></div>
            <div><dt>Required education</dt><dd>{displayList(selectedJob.required_education)}</dd></div>
            <div><dt>Eligible branches</dt><dd>{displayList(selectedJob.eligible_branches)}</dd></div>
            <div><dt>Must-have skills</dt><dd>{displayList(selectedJob.must_have_skills)}</dd></div>
            <div><dt>Good-to-have skills</dt><dd>{displayList(selectedJob.good_to_have_skills)}</dd></div>
          </dl>
          <div className="job-description">
            <h3>Description</h3>
            <p>{selectedJob.job_description}</p>
          </div>
          {selectedJob.job_responsibilities && (
            <div className="job-description">
              <h3>Responsibilities</h3>
              <p>{selectedJob.job_responsibilities}</p>
            </div>
          )}
        </section>
      )}
    </main>
  );
}
