import { Outlet, useLocation } from "react-router-dom";
import { useThemeStore } from "../store/useThemeStore";
import { BottomNav } from "./BottomNav";
import { MoonIcon, SunIcon } from "./icons";

const TITLES: Record<string, string> = {
  "/": "Dialogue Studio",
  "/new": "New Dialogue",
  "/projects": "My Projects",
  "/voices": "Voice Library",
  "/settings": "Settings",
};

function titleFor(pathname: string): string {
  if (TITLES[pathname]) return TITLES[pathname];
  if (pathname.startsWith("/projects/")) return "Project Editor";
  return "Dialogue Studio";
}

export function AppLayout() {
  const { theme, toggle } = useThemeStore();
  const { pathname } = useLocation();

  return (
    <div className="app-shell">
      <header className="top-bar">
        <h1>{titleFor(pathname)}</h1>
        <button className="icon-btn" onClick={toggle} aria-label="Toggle theme">
          {theme === "dark" ? <SunIcon /> : <MoonIcon />}
        </button>
      </header>
      <main className="page-content">
        <Outlet />
      </main>
      <BottomNav />
    </div>
  );
}
