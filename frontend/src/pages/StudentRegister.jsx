import { useState } from "react";
import { Link } from "react-router-dom";
import AuthShell from "../components/AuthShell.jsx";
import { registerStudent } from "../services/api.js";

const initialForm = {
  registration_number: "",
  first_name: "",
  last_name: "",
  date_of_birth: "",
  location: "",
  email: "",
  contact_number: "",
  password: "",
  experience_type: "Fresher",
  technical_skills: "",
  soft_skills: "",
  hobbies: "",
  interests: "",
  preferred_job_positions: "",
  preferred_job_locations: "",
};

const emptyEducation = {
  category: "10th",
  institution: "",
  board_university: "",
  passing_year: "",
  percentage: "",
  cgpa: "",
  qualification_details: "",
};

function Field({ label, name, value, onChange, type = "text", required = false, ...props }) {
  return (
    <label className="form-field">
      <span>{label}{required && <span className="required-mark"> *</span>}</span>
      <input
        name={name}
        type={type}
        value={value}
        onChange={onChange}
        required={required}
        {...props}
      />
    </label>
  );
}

function toList(value) {
  return value.split(",").map((item) => item.trim()).filter(Boolean);
}

export default function StudentRegister() {
  const [form, setForm] = useState(initialForm);
  const [education, setEducation] = useState([{ ...emptyEducation }]);
  const [showPassword, setShowPassword] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  function updateForm(event) {
    setForm((current) => ({ ...current, [event.target.name]: event.target.value }));
  }

  function updateEducation(index, event) {
    setEducation((current) =>
      current.map((record, row) =>
        row === index ? { ...record, [event.target.name]: event.target.value } : record,
      ),
    );
  }

  function validate() {
    if (form.password.length < 12) return "Password must be at least 12 characters.";
    if (education.some((record) => !record.institution.trim() || !record.board_university.trim() || !record.passing_year)) {
      return "Complete the institution, board/university, and passing year for each education record.";
    }
    if (education.some((record) => !record.percentage && !record.cgpa)) {
      return "Enter either percentage or CGPA for each education record.";
    }
    return "";
  }

  async function submit(event) {
    event.preventDefault();
    setError("");
    setSuccess("");
    const validationError = validate();
    if (validationError) {
      setError(validationError);
      return;
    }

    const payload = {
      ...form,
      registration_number: form.registration_number.trim(),
      first_name: form.first_name.trim(),
      last_name: form.last_name.trim(),
      location: form.location.trim(),
      email: form.email.trim().toLowerCase(),
      contact_number: form.contact_number.trim(),
      education: education.map((record) => ({
        ...record,
        passing_year: Number(record.passing_year),
        percentage: record.percentage === "" ? null : Number(record.percentage),
        cgpa: record.cgpa === "" ? null : Number(record.cgpa),
      })),
      technical_skills: toList(form.technical_skills),
      soft_skills: toList(form.soft_skills),
      hobbies: toList(form.hobbies),
      interests: toList(form.interests),
      preferred_job_positions: toList(form.preferred_job_positions),
      preferred_job_locations: toList(form.preferred_job_locations),
    };

    setLoading(true);
    try {
      const result = await registerStudent(payload);
      setSuccess(result.message);
      setForm(initialForm);
      setEducation([{ ...emptyEducation }]);
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <AuthShell
      eyebrow="Student registration"
      title="Create your account"
      description="Submit your student details for administrator approval."
    >
      <form className="auth-form register-form" onSubmit={submit}>
        {error && <p className="notice notice-error" role="alert">{error}</p>}
        {success && <p className="notice notice-success" role="status">{success}</p>}

        <fieldset className="form-section">
          <legend>Personal details</legend>
          <div className="form-grid">
            <Field label="Registration number" name="registration_number" value={form.registration_number} onChange={updateForm} required maxLength={64} />
            <Field label="Date of birth" name="date_of_birth" value={form.date_of_birth} onChange={updateForm} type="date" required max={new Date().toISOString().slice(0, 10)} />
            <Field label="First name" name="first_name" value={form.first_name} onChange={updateForm} required maxLength={100} />
            <Field label="Last name" name="last_name" value={form.last_name} onChange={updateForm} required maxLength={100} />
            <Field label="Location" name="location" value={form.location} onChange={updateForm} required maxLength={160} />
            <Field label="Contact number" name="contact_number" value={form.contact_number} onChange={updateForm} required minLength={7} maxLength={32} type="tel" />
            <Field label="Email address" name="email" value={form.email} onChange={updateForm} required type="email" autoComplete="email" maxLength={254} />
            <label className="form-field">
              <span>Password <span className="required-mark">*</span></span>
              <span className="password-input">
                <input name="password" type={showPassword ? "text" : "password"} value={form.password} onChange={updateForm} required minLength={12} maxLength={72} autoComplete="new-password" />
                <button className="text-button" type="button" onClick={() => setShowPassword((value) => !value)} aria-label={showPassword ? "Hide password" : "Show password"}>
                  {showPassword ? "Hide" : "Show"}
                </button>
              </span>
              <small>Use at least 12 characters.</small>
            </label>
          </div>
        </fieldset>

        <fieldset className="form-section">
          <legend>Education</legend>
          <p className="section-help">Add each completed or current qualification. Enter percentage or CGPA.</p>
          {education.map((record, index) => (
            <div className="education-record" key={index}>
              <div className="record-heading">
                <h3>Academic record {index + 1}</h3>
                {education.length > 1 && <button className="text-button remove-button" type="button" onClick={() => setEducation((items) => items.filter((_, row) => row !== index))}>Remove</button>}
              </div>
              <div className="form-grid">
                <label className="form-field">
                  <span>Education category <span className="required-mark">*</span></span>
                  <select name="category" value={record.category} onChange={(event) => updateEducation(index, event)} required>
                    {["10th", "12th", "Graduation", "Post Graduation", "Other"].map((item) => <option key={item}>{item}</option>)}
                  </select>
                </label>
                <Field label="Institution" name="institution" value={record.institution} onChange={(event) => updateEducation(index, event)} required maxLength={200} />
                <Field label="Board / university" name="board_university" value={record.board_university} onChange={(event) => updateEducation(index, event)} required maxLength={200} />
                <Field label="Passing year" name="passing_year" value={record.passing_year} onChange={(event) => updateEducation(index, event)} required type="number" min="1900" max={new Date().getFullYear() + 10} />
                <Field label="Percentage" name="percentage" value={record.percentage} onChange={(event) => updateEducation(index, event)} type="number" min="0" max="100" step="0.01" />
                <Field label="CGPA" name="cgpa" value={record.cgpa} onChange={(event) => updateEducation(index, event)} type="number" min="0" max="10" step="0.01" />
                <Field label="Qualification details" name="qualification_details" value={record.qualification_details} onChange={(event) => updateEducation(index, event)} maxLength={2000} />
              </div>
            </div>
          ))}
          <button className="button button-secondary" type="button" onClick={() => setEducation((items) => [...items, { ...emptyEducation }])}>Add education record</button>
        </fieldset>

        <fieldset className="form-section">
          <legend>Experience and preferences</legend>
          <div className="form-grid">
            <label className="form-field">
              <span>Experience type <span className="required-mark">*</span></span>
              <select name="experience_type" value={form.experience_type} onChange={updateForm} required>
                {["Fresher", "Internship", "Work experience", "Other"].map((item) => <option key={item}>{item}</option>)}
              </select>
            </label>
            <Field label="Technical skills" name="technical_skills" value={form.technical_skills} onChange={updateForm} placeholder="Python, React, SQL" />
            <Field label="Soft skills" name="soft_skills" value={form.soft_skills} onChange={updateForm} placeholder="Communication, teamwork" />
            <Field label="Hobbies" name="hobbies" value={form.hobbies} onChange={updateForm} placeholder="Reading, chess" />
            <Field label="Interests" name="interests" value={form.interests} onChange={updateForm} placeholder="Data science, design" />
            <Field label="Preferred job positions" name="preferred_job_positions" value={form.preferred_job_positions} onChange={updateForm} placeholder="Software developer, analyst" />
            <Field label="Preferred job locations" name="preferred_job_locations" value={form.preferred_job_locations} onChange={updateForm} placeholder="Bengaluru, Pune" />
          </div>
          <p className="section-help">For list fields, separate each item with a comma.</p>
        </fieldset>

        <button className="button button-primary button-wide" type="submit" disabled={loading}>
          {loading ? "Submitting registration…" : "Submit registration"}
        </button>
        <p className="form-footer">Already registered? <Link to="/login">Student login</Link></p>
      </form>
    </AuthShell>
  );
}
