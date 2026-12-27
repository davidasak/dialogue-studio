import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { api, ApiError } from "../api/client";

const PLACEHOLDER = `David: Hello, Sarah. How are you today?

Sarah: I'm fine, David. Thank you for asking.

David: Have you started learning Japanese?

Sarah: Yes, I've been practising every day.`;

export function NewProject() {
  const [title, setTitle] = useState("Untitled Dialogue");
  const [script, setScript] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);
  const navigate = useNavigate();

  async function handleCreate() {
    setError(null);
    if (!script.trim()) {
      setError("Paste a dialogue script first.");
      return;
    }
    setSubmitting(true);
    try {
      const project = await api.createProject(title.trim() || "Untitled Dialogue", script);
      navigate(`/projects/${project.id}`);
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Something went wrong creating the project.");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div>
      <div className="card">
        <div className="field">
          <label htmlFor="title">Project title</label>
          <input id="title" type="text" value={title} onChange={(e) => setTitle(e.target.value)} />
        </div>

        <div className="field">
          <label htmlFor="script">Paste your dialogue</label>
          <textarea
            id="script"
            placeholder={PLACEHOLDER}
            value={script}
            onChange={(e) => setScript(e.target.value)}
            rows={14}
          />
          <p className="muted" style={{ marginTop: 8 }}>
            Use "Name: line" or "Name - line" on each line. Blank lines separate turns; lines with no
            speaker continue the previous speaker's turn.
          </p>
        </div>

        {error && <div className="error-banner">{error}</div>}

        <button className="btn btn-solid btn-block" onClick={handleCreate} disabled={submitting}>
          {submitting ? "Detecting speakers..." : "Detect Speakers & Continue"}
        </button>
      </div>
    </div>
  );
}
