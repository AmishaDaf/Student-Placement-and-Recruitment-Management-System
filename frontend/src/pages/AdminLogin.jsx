import { useState } from "react";
import { Navigate, useLocation, useNavigate } from "react-router-dom";
import AuthShell from "../components/AuthShell.jsx";
import { useAuth } from "../context/AuthContext.jsx";

export default function AdminLogin() {
  const { user, loading: authLoading, signIn } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(location.state?.logoutError ?? "");

  if (!authLoading && user?.role === "admin") return <Navigate to="/admin" replace />;
  if (!authLoading && user?.role === "student") return <Navigate to="/student" replace />;

  async function submit(event) {
    event.preventDefault();
    setError("");
    setLoading(true);
    try {
      await signIn(email.trim().toLowerCase(), password, "admin");
      navigate(location.state?.from?.pathname || "/admin", { replace: true });
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <AuthShell eyebrow="Administrator" title="Admin sign in" description="Sign in to review student registrations.">
      <form className="auth-form" onSubmit={submit}>
        {error && <p className="notice notice-error" role="alert">{error}</p>}
        <label className="form-field">
          <span>Email address</span>
          <input type="email" value={email} onChange={(event) => setEmail(event.target.value)} autoComplete="username" required />
        </label>
        <label className="form-field">
          <span>Password</span>
          <span className="password-input">
            <input type={showPassword ? "text" : "password"} value={password} onChange={(event) => setPassword(event.target.value)} autoComplete="current-password" required />
            <button className="text-button" type="button" onClick={() => setShowPassword((value) => !value)} aria-label={showPassword ? "Hide password" : "Show password"}>{showPassword ? "Hide" : "Show"}</button>
          </span>
        </label>
        <button className="button button-primary button-wide" type="submit" disabled={loading}>{loading ? "Signing in…" : "Sign in as admin"}</button>
      </form>
    </AuthShell>
  );
}
