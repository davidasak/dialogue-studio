import { NavLink } from "react-router-dom";
import { FolderIcon, HomeIcon, MicIcon, PlusCircleIcon, SettingsIcon } from "./icons";

const items = [
  { to: "/", label: "Dashboard", icon: HomeIcon, end: true },
  { to: "/new", label: "New", icon: PlusCircleIcon, end: false },
  { to: "/projects", label: "Projects", icon: FolderIcon, end: false },
  { to: "/voices", label: "Voices", icon: MicIcon, end: false },
  { to: "/settings", label: "Settings", icon: SettingsIcon, end: false },
];

export function BottomNav() {
  return (
    <nav className="bottom-nav">
      {items.map(({ to, label, icon: Icon, end }) => (
        <NavLink key={to} to={to} end={end} className={({ isActive }) => `bottom-nav-item${isActive ? " active" : ""}`}>
          <Icon />
          <span>{label}</span>
        </NavLink>
      ))}
    </nav>
  );
}
