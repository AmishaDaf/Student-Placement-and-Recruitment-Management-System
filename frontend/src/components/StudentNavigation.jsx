import { useState } from "react";
import { Link, NavLink } from "react-router-dom";
import { useAuth } from "../context/AuthContext.jsx";

const navigationItems = [
  { to: "/student/dashboard", label: "Dashboard", end: true },
  { to: "/student/jobs", label: "Job openings" },
  { to: "/student/applications", label: "My applications" },
  { to: "/student/profile", label: "Profile" },
];

export default function StudentNavigation() {
  const { signOut } = useAuth();
  const [menuOpen, setMenuOpen] = useState(false);

  async function handleSignOut() {
    setMenuOpen(false);
    await signOut();
  }

  return (
    <header className="student-header">
      <Link className="brand-link" to="/student/dashboard">
        Campus Placement
      </Link>
      <button
        className={`student-menu-toggle${menuOpen ? " is-open" : ""}`}
        type="button"
        aria-label={menuOpen ? "Close student menu" : "Open student menu"}
        aria-expanded={menuOpen}
        aria-controls="student-navigation"
        onClick={() => setMenuOpen((open) => !open)}
      >
        <span />
        <span />
        <span />
      </button>
      <nav
        className={`student-nav${menuOpen ? " is-open" : ""}`}
        id="student-navigation"
        aria-label="Student navigation"
      >
        {navigationItems.map(({ to, label, end }) => (
          <NavLink
            end={end}
            key={to}
            to={to}
            onClick={() => setMenuOpen(false)}
          >
            {label}
          </NavLink>
        ))}
        <button type="button" onClick={handleSignOut}>
          Sign out
        </button>
      </nav>
    </header>
  );
}
