import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api/client";
import type { ProjectSummary } from "../api/types";
import { TrashIcon } from "../layout/icons";

export function MyProjects() {
  const [projects, setProjects] = useState<ProjectSummary[] | null>(null);
  const [error, setError] = useState<string | null>(null);

  function load() {
    api
      .listProjects()
      .then(setProjects)
      .catch((e) => setError(e.message));
  }

  useEffect(load, []);

  async function handleDelete(id: string, e: React.MouseEvent) {
    e.preventDefault();
    e.stopPropagation();
    if (!confirm("Delete this project? This cannot be undone.")) return;
    await api.deleteProject(id);
    load();
  }

  return (
    <div className="card">
      {error && <p className="muted">Could not load projects: {error}</p>}
      {projects === null && !error && <p className="muted">Loading...</p>}
      {projects?.length === 0 && (
        <div className="empty-state">
          <p>No projects yet.</p>
        </div>
      )}
      {projects?.map((p) => (
        <Link key={p.id} to={`/projects/${p.id}`} className="list-item">
          <div>
            <div style={{ fontWeight: 600, fontSize: 14 }}>{p.title}</div>
            <div className="muted">
              {p.audio_language.toUpperCase()} audio &middot; {p.subtitle_language.toUpperCase()} subtitles &middot;{" "}
              {new Date(p.updated_at).toLocaleDateString()}
            </div>
          </div>
          <button className="icon-btn" onClick={(e) => handleDelete(p.id, e)} aria-label="Delete project">
            <TrashIcon size={16} />
          </button>
        </Link>
      ))}
    </div>
  );
}
