import { useEffect, useState } from "react";
import StudentNavigation from "../components/StudentNavigation.jsx";
import {
  addStudentEducation,
  deleteStudentEducation,
  downloadResume,
  getStudentProfile,
  getResumeMetadata,
  updateStudentProfile,
  uploadResume,
} from "../services/api.js";

const blankEducation = {
  category: "10th",
  institution: "",
  board_university: "",
  passing_year: "",
  percentage: "",
  cgpa: "",
  qualification_details: "",
};

function listToText(value) {
  return Array.isArray(value) ? value.join(", ") : "";
}

function textToList(value) {
  return value.split(",").map((item) => item.trim()).filter(Boolean);
}

export default function StudentProfile() {
  const [profile, setProfile] = useState(null);
  const [form, setForm] = useState(null);
  const [education, setEducation] = useState(blankEducation);
  const [resume, setResume] = useState(null);
  const [resumeFile, setResumeFile] = useState(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  async function loadProfile() {
    setError("");
    try {
      const [profileResult, resumeResult] = await Promise.all([
        getStudentProfile(),
        getResumeMetadata().catch((requestError) => {
          if (requestError.status === 404) return null;
          throw requestError;
        }),
      ]);
      const student = profileResult.data.student;
      setProfile(student);
      setResume(resumeResult?.data?.resume ?? student.resume);
      setForm({
        first_name: student.first_name || "",
        last_name: student.last_name || "",
        date_of_birth: student.date_of_birth || "",
        location: student.location || "",
        contact_number: student.contact_number || "",
        experience_type: student.experience_type || "Fresher",
        technical_skills: listToText(student.technical_skills),
        soft_skills: listToText(student.soft_skills),
        hobbies: listToText(student.hobbies),
        interests: listToText(student.interests),
        preferred_job_positions: listToText(student.preferred_job_positions),
        preferred_job_locations: listToText(student.preferred_job_locations),
      });
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => { loadProfile(); }, []);

  function updateForm(event) {
    setForm((current) => ({ ...current, [event.target.name]: event.target.value }));
  }

  async function saveProfile(event) {
    event.preventDefault();
    setSaving(true);
    setError("");
    setSuccess("");
    const payload = {
      ...form,
      technical_skills: textToList(form.technical_skills),
      soft_skills: textToList(form.soft_skills),
      hobbies: textToList(form.hobbies),
      interests: textToList(form.interests),
      preferred_job_positions: textToList(form.preferred_job_positions),
      preferred_job_locations: textToList(form.preferred_job_locations),
    };
    try {
      const result = await updateStudentProfile(payload);
      setProfile(result.data.student);
      setSuccess("Profile updated successfully.");
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setSaving(false);
    }
  }

  async function submitEducation(event) {
    event.preventDefault();
    setError("");
    setSuccess("");
    if (!education.percentage && !education.cgpa) {
      setError("Enter percentage or CGPA for this education record.");
      return;
    }
    try {
      await addStudentEducation({
        ...education,
        passing_year: Number(education.passing_year),
        percentage: education.percentage === "" ? null : Number(education.percentage),
        cgpa: education.cgpa === "" ? null : Number(education.cgpa),
      });
      setEducation(blankEducation);
      setSuccess("Education record added.");
      await loadProfile();
    } catch (requestError) {
      setError(requestError.message);
    }
  }

  async function removeEducation(educationId) {
    setError("");
    try {
      await deleteStudentEducation(educationId);
      setSuccess("Education record deleted.");
      await loadProfile();
    } catch (requestError) {
      setError(requestError.message);
    }
  }

  async function submitResume(event) {
    event.preventDefault();
    setError("");
    setSuccess("");
    try {
      const result = await uploadResume(resumeFile);
      setResume(result.data.resume);
      setResumeFile(null);
      setSuccess("Resume uploaded successfully.");
      await loadProfile();
    } catch (requestError) {
      setError(requestError.message);
    }
  }

  if (loading) {
    return (
      <main className="student-layout">
        <StudentNavigation />
        <div className="student-content"><p className="status-message">Loading profile…</p></div>
      </main>
    );
  }

  return (
    <main className="student-layout">
      <StudentNavigation />
      <div className="student-content profile-content">
        <header className="profile-heading">
          <div>
            <p className="eyebrow">Student profile</p>
            <h1>{profile?.first_name} {profile?.last_name}</h1>
          </div>
          <div className="completion-badge">{profile?.profile_completion_percentage ?? 0}% complete</div>
        </header>
        {error && <p className="notice notice-error" role="alert">{error}</p>}
        {success && <p className="notice notice-success" role="status">{success}</p>}
        {form && (
          <form className="detail-card profile-form" onSubmit={saveProfile}>
            <h2>Personal information</h2>
            <div className="form-grid">
              {[
                ["first_name", "First name", "text"],
                ["last_name", "Last name", "text"],
                ["date_of_birth", "Date of birth", "date"],
                ["location", "Location", "text"],
                ["contact_number", "Contact number", "tel"],
                ["experience_type", "Experience type", "text"],
                ["technical_skills", "Technical skills", "text"],
                ["soft_skills", "Soft skills", "text"],
                ["hobbies", "Hobbies", "text"],
                ["interests", "Interests", "text"],
                ["preferred_job_positions", "Preferred job positions", "text"],
                ["preferred_job_locations", "Preferred job locations", "text"],
              ].map(([name, label, type]) => (
                <label className="form-field" key={name}>
                  <span>{label}</span>
                  <input name={name} type={type} value={form[name]} onChange={updateForm} required={["first_name", "last_name", "date_of_birth", "location", "contact_number", "experience_type"].includes(name)} />
                </label>
              ))}
            </div>
            <p className="section-help">Separate lists with commas.</p>
            <button className="button button-primary" type="submit" disabled={saving}>{saving ? "Saving…" : "Save profile"}</button>
          </form>
        )}

        <section className="detail-card">
          <h2>Academic information</h2>
          {profile?.education?.map((record) => (
            <article className="education-summary" key={record.id}>
              <div className="record-heading">
                <h3>{record.category} · {record.qualification_details || "Qualification"}</h3>
                <button className="text-button remove-button" type="button" onClick={() => removeEducation(record.id)}>Delete</button>
              </div>
              <dl className="detail-grid">
                <div><dt>Institution</dt><dd>{record.institution}</dd></div>
                <div><dt>Board / university</dt><dd>{record.board_university}</dd></div>
                <div><dt>Passing year</dt><dd>{record.passing_year}</dd></div>
                <div><dt>Percentage</dt><dd>{record.percentage ?? "—"}</dd></div>
                <div><dt>CGPA</dt><dd>{record.cgpa ?? "—"}</dd></div>
              </dl>
            </article>
          ))}
          <form className="education-add-form" onSubmit={submitEducation}>
            <h3>Add education record</h3>
            <div className="form-grid">
              <label className="form-field"><span>Category</span><select value={education.category} onChange={(event) => setEducation((current) => ({ ...current, category: event.target.value }))}>{["10th", "12th", "Graduation", "Post Graduation", "Other"].map((item) => <option key={item}>{item}</option>)}</select></label>
              <label className="form-field"><span>Institution</span><input value={education.institution} onChange={(event) => setEducation((current) => ({ ...current, institution: event.target.value }))} required /></label>
              <label className="form-field"><span>Board / university</span><input value={education.board_university} onChange={(event) => setEducation((current) => ({ ...current, board_university: event.target.value }))} required /></label>
              <label className="form-field"><span>Passing year</span><input type="number" min="1900" max={new Date().getFullYear() + 10} value={education.passing_year} onChange={(event) => setEducation((current) => ({ ...current, passing_year: event.target.value }))} required /></label>
              <label className="form-field"><span>Percentage</span><input type="number" min="0" max="100" step="0.01" value={education.percentage} onChange={(event) => setEducation((current) => ({ ...current, percentage: event.target.value }))} /></label>
              <label className="form-field"><span>CGPA</span><input type="number" min="0" max="10" step="0.01" value={education.cgpa} onChange={(event) => setEducation((current) => ({ ...current, cgpa: event.target.value }))} /></label>
              <label className="form-field"><span>Qualification details</span><input value={education.qualification_details} onChange={(event) => setEducation((current) => ({ ...current, qualification_details: event.target.value }))} /></label>
            </div>
            <button className="button button-secondary" type="submit">Add education</button>
          </form>
        </section>

        <section className="detail-card" id="resume">
          <h2>Resume</h2>
          {resume ? (
            <div className="resume-summary">
              <p><strong>{resume.filename}</strong></p>
              <p>{resume.mime_type} · {Math.ceil((resume.size_bytes || 0) / 1024)} KB</p>
              <button className="button button-secondary" type="button" onClick={() => downloadResume().catch((requestError) => setError(requestError.message))}>View / download</button>
            </div>
          ) : <p className="status-message">No resume uploaded.</p>}
          <form className="resume-form" onSubmit={submitResume}>
            <label className="form-field">
              <span>{resume ? "Replace resume (PDF only)" : "Upload resume (PDF only)"}</span>
              <input type="file" accept=".pdf,application/pdf" onChange={(event) => setResumeFile(event.target.files?.[0] || null)} required />
            </label>
            <button className="button button-primary" type="submit">{resume ? "Replace resume" : "Upload resume"}</button>
          </form>
        </section>
      </div>
    </main>
  );
}
