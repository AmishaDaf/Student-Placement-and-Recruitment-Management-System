import { Navigate, Outlet, useLocation } from "react-router-dom";
import { useAuth } from "../context/AuthContext.jsx";

export default function ProtectedRoute({ roles }) {
  const { user, loading } = useAuth();
  const location = useLocation();

  if (loading) {
    return <main className="page-shell"><p className="status-message">Checking your session…</p></main>;
  }
  if (!user) {
    const destination = roles.includes("admin") ? "/admin/login" : "/login";
    return <Navigate to={destination} replace state={{ from: location }} />;
  }
  if (!roles.includes(user.role)) {
    return <Navigate to={user.role === "admin" ? "/admin/students" : "/student"} replace />;
  }
  return <Outlet />;
}
