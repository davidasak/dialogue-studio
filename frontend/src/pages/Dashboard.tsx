import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api/client";
import type { ProjectSummary } from "../api/types";
import { PlusCircleIcon } from "../layout/icons";

export function Dashboard() {
  const [projects, setProjects] = useState<ProjectSummary[] | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api
      .listProjects()
      .then(setProjects)
      .catch((e) => setError(e.message));
  }, []);

  return (
    <div>
      <div className="hero-card">
        <h2>Turn a script into a conversation</h2>
        <p>Paste multi-speaker dialogue and get back real multilingual audio with synced subtitles.</p>
        <Link to="/new" className="btn btn-primary btn-block">
          <PlusCircleIcon size={18} />
          Create New Dialogue
        </Link>
      </div>

      <div className="card" style={{ marginTop: 16 }}>
        <p className="section-title">Recent Projects</p>
        {error && <p className="muted">Could not load projects: {error}</p>}
        {!error && projects === null && <p className="muted">Loading...</p>}
        {projects && projects.length === 0 && <p className="muted">No projects yet. Create your first one above.</p>}
        {projects?.slice(0, 5).map((p) => (
          <Link key={p.id} to={`/projects/${p.id}`} className="list-item">
            <div>
              <div style={{ fontWeight: 600, fontSize: 14 }}>{p.title}</div>
              <div className="muted">
                {p.audio_language.toUpperCase()} audio &middot; {p.subtitle_language.toUpperCase()} subtitles
              </div>
            </div>
            <span className="badge">{p.mode}</span>
          </Link>
        ))}
        {projects && projects.length > 5 && (
          <Link to="/projects" className="muted" style={{ display: "block", marginTop: 10 }}>
            View all {projects.length} projects &rarr;
          </Link>
        )}
      </div>
    </div>
  );
}
