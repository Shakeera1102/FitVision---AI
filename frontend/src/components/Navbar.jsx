import { NavLink, Link } from "react-router-dom";

const links = [
  { to: "/", label: "Home", end: true },
  { to: "/profile", label: "Profile" },
  { to: "/workout", label: "Workout" },
  { to: "/diet", label: "Diet" },
  { to: "/vision", label: "Vision AI" },
  { to: "/dashboard", label: "Dashboard" },
  { to: "/coach", label: "Coach" },
];

export default function Navbar() {
  return (
    <nav className="nav">
      <div className="nav-inner">
        <Link to="/" className="brand">
          <span className="brand-mark">F</span>
          <span>FitVision <span style={{ background: "var(--grad)", WebkitBackgroundClip: "text", backgroundClip: "text", color: "transparent" }}>AI</span></span>
        </Link>
        <div className="nav-links">
          {links.map((l) => (
            <NavLink key={l.to} to={l.to} end={l.end}
              className={({ isActive }) => "nav-link" + (isActive ? " active" : "")}>
              {l.label}
            </NavLink>
          ))}
        </div>
      </div>
    </nav>
  );
}
