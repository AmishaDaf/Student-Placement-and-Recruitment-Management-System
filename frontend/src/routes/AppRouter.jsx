import { Navigate, Route, Routes } from "react-router-dom";
import ProtectedRoute from "../components/ProtectedRoute.jsx";
import AdminLayout from "../layouts/AdminLayout.jsx";
import AdminDashboard from "../pages/AdminDashboard.jsx";
import AdminLogin from "../pages/AdminLogin.jsx";
import AdminPendingStudents from "../pages/AdminPendingStudents.jsx";
import AdminStudentDetails from "../pages/AdminStudentDetails.jsx";
import HealthPage from "../pages/HealthPage.jsx";
import StudentAccess from "../pages/StudentAccess.jsx";
import StudentLogin from "../pages/StudentLogin.jsx";
import StudentRegister from "../pages/StudentRegister.jsx";
import StudentDashboard from "../pages/StudentDashboard.jsx";
import StudentProfile from "../pages/StudentProfile.jsx";
import StudentJobs from "../pages/StudentJobs.jsx";
import StudentJobDetails from "../pages/StudentJobDetails.jsx";
import AdminJobs from "../pages/AdminJobs.jsx";
import AdminJobEligibility from "../pages/AdminJobEligibility.jsx";
import AdminApplications from "../pages/AdminApplications.jsx";
import MyApplications from "../pages/MyApplications.jsx";

export default function AppRouter() {
  return (
    <Routes>
      <Route path="/" element={<HealthPage />} />
      <Route path="/register" element={<StudentRegister />} />
      <Route path="/login" element={<StudentLogin />} />
      <Route path="/admin/login" element={<AdminLogin />} />
      <Route element={<ProtectedRoute roles={["student"]} />}>
        <Route path="/student" element={<StudentAccess />} />
        <Route path="/student/dashboard" element={<StudentDashboard />} />
        <Route path="/student/profile" element={<StudentProfile />} />
        <Route path="/student/jobs" element={<StudentJobs />} />
        <Route path="/student/jobs/:jobId" element={<StudentJobDetails />} />
        <Route path="/student/applications" element={<MyApplications />} />
      </Route>
      <Route element={<ProtectedRoute roles={["admin"]} />}>
        <Route path="/admin" element={<AdminLayout />}>
          <Route index element={<AdminDashboard />} />
          <Route path="students" element={<AdminPendingStudents />} />
          <Route path="students/:studentId" element={<AdminStudentDetails />} />
          <Route path="jobs" element={<AdminJobs />} />
          <Route path="jobs/:jobId/eligibility" element={<AdminJobEligibility />} />
          <Route path="applications" element={<AdminApplications />} />
        </Route>
      </Route>
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
