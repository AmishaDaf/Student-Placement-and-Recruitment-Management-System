const API_BASE_URL = (
  import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:5000"
).replace(/\/+$/, "");

export class ApiError extends Error {
  constructor(message, status = 0, errors = null) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.errors = errors;
  }
}

function csrfToken() {
  const entry = document.cookie
    .split("; ")
    .find((cookie) => cookie.startsWith("csrf_access_token="));
  return entry ? decodeURIComponent(entry.split("=").slice(1).join("=")) : "";
}

function errorMessage(status, message) {
  if (message) return message;
  if (status === 400) return "Please check the information you entered.";
  if (status === 401) return "Your session has expired or your credentials are invalid.";
  if (status === 403) return "You do not have permission to perform this action.";
  if (status === 409) return "This email or registration number is already registered.";
  if (status >= 500) return "The server could not complete your request. Please try again.";
  return `Request failed (HTTP ${status}).`;
}

function formatValidationErrors(errors) {
  if (!errors || typeof errors !== "object") return "";
  const messages = [];
  Object.entries(errors).forEach(([field, fieldErrors]) => {
    const values = Array.isArray(fieldErrors) ? fieldErrors : [fieldErrors];
    values.forEach((value) => {
      if (typeof value === "string") {
        messages.push(`${field}: ${value}`);
      }
    });
  });
  return messages.join(" ");
}

export async function apiRequest(path, {
  method = "GET",
  body,
  headers = {},
  allowStatuses = [],
} = {}) {
  const requestHeaders = { ...headers };
  if (body !== undefined) requestHeaders["Content-Type"] = "application/json";
  if (!["GET", "HEAD", "OPTIONS"].includes(method.toUpperCase())) {
    const csrf = csrfToken();
    if (csrf) requestHeaders["X-CSRF-TOKEN"] = csrf;
  }

  let response;
  try {
    response = await fetch(`${API_BASE_URL}${path}`, {
      method,
      credentials: "include",
      headers: requestHeaders,
      body: body === undefined ? undefined : JSON.stringify(body),
    });
  } catch {
    throw new ApiError(
      "Could not reach the backend. Check that Flask is running and VITE_API_BASE_URL is correct.",
    );
  }

  let result = {};
  try {
    result = await response.json();
  } catch {
    if (response.ok) throw new ApiError("Backend returned an invalid response.", response.status);
  }

  if (!response.ok && !allowStatuses.includes(response.status)) {
    if (response.status === 401 && !path.includes("/login")) {
      window.dispatchEvent(new Event("auth:expired"));
    }
    const validationDetails = formatValidationErrors(result.errors);
    throw new ApiError(
      validationDetails
        ? `${result.message || "Validation failed."} ${validationDetails}`
        : errorMessage(response.status, result.message),
      response.status,
      result.errors ?? null,
    );
  }
  return result;
}

export async function getHealth() {
  const result = await apiRequest("/api/health", { allowStatuses: [503] });
  if (
    !result ||
    typeof result.application !== "string" ||
    typeof result.database !== "string"
  ) {
    throw new ApiError("Backend returned an invalid health-check response.");
  }
  return result;
}

export function registerStudent(payload) {
  return apiRequest("/api/auth/register", { method: "POST", body: payload });
}

export function studentLogin(payload) {
  return apiRequest("/api/auth/login", { method: "POST", body: payload });
}

export function adminLogin(payload) {
  return apiRequest("/api/auth/admin/login", { method: "POST", body: payload });
}

export function getCurrentUser() {
  return apiRequest("/api/auth/me");
}

export function logoutRequest() {
  return apiRequest("/api/auth/logout", { method: "DELETE" });
}

export function getPendingStudents() {
  return apiRequest("/api/admin/students/pending");
}

export function getStudentDetails(studentId) {
  return apiRequest(`/api/admin/students/${encodeURIComponent(studentId)}`);
}

export function updateStudentApproval(studentId, approvalStatus) {
  return apiRequest(`/api/admin/students/${encodeURIComponent(studentId)}/approval`, {
    method: "PUT",
    body: { approval_status: approvalStatus },
  });
}

export function getStudentProfile() {
  return apiRequest("/api/students/me/profile");
}

export function updateStudentProfile(payload) {
  return apiRequest("/api/students/me/profile", { method: "PUT", body: payload });
}

export function updateSkillsAndPreferences(payload) {
  return apiRequest("/api/students/me/skills-and-preferences", {
    method: "PUT",
    body: payload,
  });
}

export function getStudentEducation() {
  return apiRequest("/api/students/me/education");
}

export function addStudentEducation(payload) {
  return apiRequest("/api/students/me/education", { method: "POST", body: payload });
}

export function updateStudentEducation(educationId, payload) {
  return apiRequest(`/api/students/me/education/${encodeURIComponent(educationId)}`, {
    method: "PUT",
    body: payload,
  });
}

export function deleteStudentEducation(educationId) {
  return apiRequest(`/api/students/me/education/${encodeURIComponent(educationId)}`, {
    method: "DELETE",
  });
}

export function getResumeMetadata() {
  return apiRequest("/api/students/me/resume");
}

export async function uploadResume(file) {
  if (!file) throw new ApiError("Select a PDF resume to upload.");
  if (file.size > 5 * 1024 * 1024) {
    throw new ApiError("Resume size must not exceed 5 MB.");
  }
  if (!file.name.toLowerCase().endsWith(".pdf")) {
    throw new ApiError("Only PDF resume files are accepted.");
  }

  const formData = new FormData();
  formData.append("resume", file);
  const csrf = csrfToken();
  let response;
  try {
    response = await fetch(`${API_BASE_URL}/api/students/me/resume`, {
      method: "POST",
      credentials: "include",
      headers: csrf ? { "X-CSRF-TOKEN": csrf } : {},
      body: formData,
    });
  } catch {
    throw new ApiError("Could not reach the backend while uploading the resume.");
  }
  let result = {};
  try {
    result = await response.json();
  } catch {
    result = {};
  }
  if (!response.ok) {
    throw new ApiError(
      errorMessage(response.status, result.message),
      response.status,
      result.errors ?? null,
    );
  }
  return result;
}

export function getResumeDownloadUrl() {
  return `${API_BASE_URL}/api/students/me/resume/download`;
}

export async function downloadResume() {
  let response;
  try {
    response = await fetch(`${API_BASE_URL}/api/students/me/resume/download`, {
      credentials: "include",
    });
  } catch {
    throw new ApiError("Could not reach the backend while downloading the resume.");
  }
  if (!response.ok) {
    let message = "Could not download the resume.";
    try {
      const result = await response.json();
      message = result.message || message;
    } catch {
      // Keep the generic download message.
    }
    throw new ApiError(message, response.status);
  }
  const blob = await response.blob();
  const disposition = response.headers.get("Content-Disposition") || "";
  const match = disposition.match(/filename="?([^";]+)"?/i);
  const filename = match?.[1] || "resume.pdf";
  const objectUrl = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = objectUrl;
  link.download = filename;
  document.body.appendChild(link);
  link.click();
  link.remove();
  URL.revokeObjectURL(objectUrl);
  return filename;
}

export function getStudentDashboard() {
  return apiRequest("/api/students/me/dashboard");
}

export function getProfileCompletion() {
  return apiRequest("/api/students/me/profile-completion");
}

export function getAdminJobs() {
  return apiRequest("/api/admin/jobs");
}

export function createAdminJob(payload) {
  return apiRequest("/api/admin/jobs", { method: "POST", body: payload });
}

export function updateAdminJob(jobId, payload) {
  return apiRequest(`/api/admin/jobs/${jobId}`, { method: "PUT", body: payload });
}

export function updateAdminJobStatus(jobId, status) {
  return apiRequest(`/api/admin/jobs/${jobId}/status`, {
    method: "PATCH",
    body: { status },
  });
}

export function deleteAdminJob(jobId) {
  return apiRequest(`/api/admin/jobs/${jobId}`, { method: "DELETE" });
}

export function getAdminJob(jobId) {
  return apiRequest(`/api/admin/jobs/${jobId}`);
}

export function getAdminJobEligibility(jobId) {
  return apiRequest(`/api/admin/jobs/${jobId}/eligibility`);
}

export function reviewJobEligibility(jobId, studentId, payload) {
  return apiRequest(`/api/admin/jobs/${jobId}/eligibility/${studentId}`, {
    method: "PUT",
    body: payload,
  });
}

export function getStudentJobs() {
  return apiRequest("/api/student/jobs");
}

export function getStudentJob(jobId) {
  return apiRequest(`/api/student/jobs/${jobId}`);
}

export function getStudentJobEligibility(jobId) {
  return apiRequest(`/api/student/jobs/${jobId}/eligibility`);
}

export function applyForJob(jobId, payload) {
  return apiRequest(`/api/student/jobs/${jobId}/applications`, {
    method: "POST",
    body: payload,
  });
}

export function getStudentApplications() {
  return apiRequest("/api/student/applications");
}

export function getStudentApplicationTracking(applicationId) {
  return apiRequest(`/api/student/applications/${applicationId}/tracking`);
}

export function getAdminApplications(filters = {}) {
  const params = new URLSearchParams();
  Object.entries(filters).forEach(([key, value]) => {
    if (value) params.set(key, value);
  });
  const suffix = params.toString() ? `?${params.toString()}` : "";
  return apiRequest(`/api/admin/applications${suffix}`);
}

export function getAdminApplication(applicationId) {
  return apiRequest(`/api/admin/applications/${applicationId}`);
}

export function getAdminJobApplications(jobId) {
  return apiRequest(`/api/admin/jobs/${jobId}/applications`);
}

export function updateAdminApplicationStatus(applicationId, payload) {
  return apiRequest(`/api/admin/applications/${applicationId}/status`, {
    method: "PUT",
    body: payload,
  });
}

export function getAdminApplicationResumeUrl(applicationId) {
  return `${API_BASE_URL}/api/admin/applications/${applicationId}/resume`;
}
