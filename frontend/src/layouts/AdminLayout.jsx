import { useState } from "react";
import { NavLink, Outlet, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext.jsx";

const navigationItems = [
  { to: "/admin", label: "Dashboard", mark: "D", end: true },
  { to: "/admin/students", label: "Student Management", mark: "S" },
  { to: "/admin/jobs", label: "Job Management", mark: "J" },
  { to: "/admin/applications", label: "Application Management", mark: "A" },
];

export default function AdminLayout() {
  const { user, signOut } = useAuth();
  const navigate = useNavigate();
  const [menuOpen, setMenuOpen] = useState(false);

  async function handleLogout() {
    setMenuOpen(false);
    try {
      await signOut();
    } catch (error) {
      navigate("/admin/login", {
        replace: true,
        state: { logoutError: error.message },
      });
    }
  }

  return (
    <div className="admin-shell">
      <aside className={`admin-sidebar${menuOpen ? " is-menu-open" : ""}`}>
        <div className="admin-sidebar-header">
          <NavLink className="admin-brand" to="/admin" end onClick={() => setMenuOpen(false)}>
            <span className="admin-brand-mark" aria-hidden="true">P</span>
            <span>
              <strong>Pathway</strong>
              <small>Placement portal</small>
            </span>
          </NavLink>
          <button
            className={`admin-menu-toggle${menuOpen ? " is-open" : ""}`}
            type="button"
            aria-label={menuOpen ? "Close admin menu" : "Open admin menu"}
            aria-expanded={menuOpen}
            aria-controls="admin-primary-navigation"
            onClick={() => setMenuOpen((open) => !open)}
          >
            <span />
            <span />
            <span />
          </button>
        </div>

        <div className="admin-nav-label">Workspace</div>
        <nav className="admin-nav" id="admin-primary-navigation" aria-label="Admin navigation">
          {navigationItems.map(({ to, label, mark, end }) => (
            <NavLink
              className={({ isActive }) =>
                `admin-nav-link${isActive ? " is-active" : ""}`
              }
              end={end}
              key={to}
              to={to}
              onClick={() => setMenuOpen(false)}
            >
              <span className="admin-nav-mark" aria-hidden="true">{mark}</span>
              <span>{label}</span>
            </NavLink>
          ))}
        </nav>

        <div className="admin-sidebar-footer">
          <div className="admin-account">
            <span className="admin-avatar" aria-hidden="true">
              {(user?.email?.[0] || "A").toUpperCase()}
            </span>
            <span className="admin-account-copy">
              <strong>Administrator</strong>
              <small title={user?.email}>{user?.email}</small>
            </span>
          </div>
          <button className="admin-logout" type="button" onClick={handleLogout}>
            <span aria-hidden="true">↗</span>
            Logout
          </button>
        </div>
      </aside>

      <div className="admin-main">
        <header className="admin-topbar">
          <div>
            <span className="admin-topbar-label">ADMINISTRATION</span>
            <span className="admin-topbar-title">Student placement</span>
          </div>
          <span className="admin-session">
            <span className="admin-session-dot" aria-hidden="true" />
            Admin workspace
          </span>
        </header>
        <div className="admin-content">
          <Outlet />
        </div>
      </div>
    </div>
  );
}
