import { useCallback, useEffect, useRef, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { api, ApiError } from "../api/client";
import { SUPPORTED_LANGUAGES } from "../api/types";
import type { Project, Segment, SegmentStatus, TTSProviderInfo } from "../api/types";
import { SpeakerCard } from "../components/SpeakerCard";
import { DownloadIcon, PauseIcon, PlayIcon, RefreshIcon } from "../layout/icons";

type Tab = "script" | "speakers" | "settings" | "generate" | "export";

const TABS: { id: Tab; label: string }[] = [
  { id: "script", label: "Script" },
  { id: "speakers", label: "Speakers" },
  { id: "settings", label: "Settings" },
  { id: "generate", label: "Generate" },
  { id: "export", label: "Export" },
];

function StatusBadge({ status }: { status: SegmentStatus }) {
  if (status === "ready") return <span className="badge badge-success">Ready</span>;
  if (status === "error") return <span className="badge badge-error">Error</span>;
  if (status === "generating") return <span className="badge">Generating...</span>;
  return <span className="badge badge-pending">Pending</span>;
}

export function ProjectEditor() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [project, setProject] = useState<Project | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [tab, setTab] = useState<Tab>("speakers");
  const [generating, setGenerating] = useState(false);
  const [jobError, setJobError] = useState<string | null>(null);
  const [regeneratingId, setRegeneratingId] = useState<string | null>(null);
  const [providers, setProviders] = useState<TTSProviderInfo[]>([{ id: "edge", label: "Microsoft Edge (free)", configured: true }]);
  const pollRef = useRef<number | null>(null);

  useEffect(() => {
    api.listProviders().then(setProviders).catch(() => {});
  }, []);

  const load = useCallback(() => {
    if (!id) return;
    api
      .getProject(id)
      .then(setProject)
      .catch((e) => setError(e instanceof ApiError ? e.message : "Failed to load project"));
  }, [id]);

  useEffect(() => {
    load();
    return () => {
      if (pollRef.current) window.clearInterval(pollRef.current);
    };
  }, [load]);

  async function patchProject(payload: Record<string, unknown>) {
    if (!id) return;
    const updated = await api.updateProjectSettings(id, payload);
    setProject(updated);
  }

  async function handleGenerate() {
    if (!id) return;
    setJobError(null);
    try {
      const job = await api.startGeneration(id);
      setGenerating(true);
      pollRef.current = window.setInterval(async () => {
        try {
          const latestJob = await api.getJob(id, job.id);
          const latestProject = await api.getProject(id);
          setProject(latestProject);
          if (latestJob.status === "done" || latestJob.status === "error") {
            if (pollRef.current) window.clearInterval(pollRef.current);
            setGenerating(false);
            if (latestJob.status === "error") setJobError(latestJob.error_message);
          }
        } catch {
          if (pollRef.current) window.clearInterval(pollRef.current);
          setGenerating(false);
        }
      }, 1200);
    } catch (e) {
      setJobError(e instanceof ApiError ? e.message : "Could not start generation");
    }
  }

  async function handleRegenerate(segmentId: string) {
    if (!id) return;
    setRegeneratingId(segmentId);
    setJobError(null);
    try {
      const updated = await api.regenerateSegment(id, segmentId);
      setProject(updated);
    } catch (e) {
      setJobError(e instanceof ApiError ? e.message : "Regeneration failed");
    } finally {
      setRegeneratingId(null);
    }
  }

  if (error) return <div className="error-banner">{error}</div>;
  if (!project) return <p className="muted">Loading project...</p>;

  const segments = [...project.segments].sort((a, b) => a.order_index - b.order_index);
  const speakerById = new Map(project.speakers.map((s) => [s.id, s]));
  const readyCount = segments.filter((s) => s.status === "ready").length;

  return (
    <div>
      <div className="tab-strip">
        {TABS.map((t) => (
          <button key={t.id} className={tab === t.id ? "active" : ""} onClick={() => setTab(t.id)}>
            {t.label}
          </button>
        ))}
      </div>

      {tab === "script" && (
        <div className="card">
          <p className="section-title">Original Script</p>
          <pre style={{ whiteSpace: "pre-wrap", fontSize: 13.5, lineHeight: 1.6, margin: 0 }}>
            {project.original_script}
          </pre>
        </div>
      )}

      {tab === "speakers" && (
        <div>
          {project.speakers.map((speaker, i) => (
            <SpeakerCard
              key={speaker.id}
              speaker={speaker}
              index={i}
              defaultLanguage={project.audio_language}
              providers={providers}
              onUpdate={(payload) => api.updateSpeaker(project.id, speaker.id, payload).then(setProject)}
              onRemove={() => {
                if (project.speakers.length <= 1) {
                  alert("A project needs at least one speaker.");
                  return;
                }
                if (confirm(`Remove ${speaker.display_name} and their lines?`)) {
                  api.removeSpeaker(project.id, speaker.id).then(setProject);
                }
              }}
            />
          ))}
          <button
            className="btn btn-ghost btn-block"
            style={{ marginTop: 10 }}
            onClick={async () => {
              const name = prompt("New speaker name:");
              if (name?.trim()) setProject(await api.addSpeaker(project.id, name.trim()));
            }}
          >
            + Add Speaker
          </button>

          <div className="card" style={{ marginTop: 16 }}>
            <p className="section-title">Correct a Line's Speaker</p>
            {segments.map((seg) => (
              <div key={seg.id} className="segment-row">
                <div className="segment-text">
                  <div className="segment-speaker">{speakerById.get(seg.speaker_id)?.display_name}</div>
                  {seg.original_text}
                </div>
                <select
                  value={seg.speaker_id}
                  onChange={(e) => api.updateSegment(project.id, seg.id, { speaker_id: e.target.value }).then(setProject)}
                  style={{ width: 130, flexShrink: 0 }}
                >
                  {project.speakers.map((s) => (
                    <option key={s.id} value={s.id}>
                      {s.display_name}
                    </option>
                  ))}
                </select>
              </div>
            ))}
          </div>
        </div>
      )}

      {tab === "settings" && (
        <div className="card">
          <p className="section-title">Language Settings</p>
          <div className="field-row">
            <div className="field">
              <label>Audio language</label>
              <select
                value={project.audio_language}
                onChange={(e) => patchProject({ audio_language: e.target.value, mode: "translate" })}
              >
                {SUPPORTED_LANGUAGES.map((l) => (
                  <option key={l.code} value={l.code}>
                    {l.label}
                  </option>
                ))}
              </select>
            </div>
            <div className="field">
              <label>Subtitle language</label>
              <select value={project.subtitle_language} onChange={(e) => patchProject({ subtitle_language: e.target.value })}>
                {SUPPORTED_LANGUAGES.map((l) => (
                  <option key={l.code} value={l.code}>
                    {l.label}
                  </option>
                ))}
              </select>
            </div>
          </div>

          <div className="field">
            <label>Dialogue mode</label>
            <select value={project.mode} onChange={(e) => patchProject({ mode: e.target.value })}>
              <option value="translate">Translate and generate</option>
              <option value="preserve">Preserve original language</option>
            </select>
            <p className="muted" style={{ marginTop: 6 }}>
              {project.mode === "preserve"
                ? "Preserve mode speaks the original script as-is — the Audio language above has no effect until you switch to “Translate and generate.”"
                : "The original script will be translated into the Audio language above before speaking."}
            </p>
          </div>

          <p className="section-title" style={{ marginTop: 20 }}>
            Subtitle Settings
          </p>
          <div className="field">
            <label>Pause between speakers ({project.pause_ms}ms)</label>
            <input
              type="range"
              min={0}
              max={1500}
              step={50}
              value={project.pause_ms}
              onChange={(e) => patchProject({ pause_ms: Number(e.target.value) })}
            />
          </div>
          <div className="list-item">
            <div style={{ fontWeight: 600, fontSize: 14 }}>Include speaker names in subtitles</div>
            <input
              type="checkbox"
              checked={project.include_speaker_names}
              onChange={(e) => patchProject({ include_speaker_names: e.target.checked })}
            />
          </div>
        </div>
      )}

      {tab === "generate" && (
        <div>
          <div className="card">
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 10 }}>
              <p className="section-title" style={{ margin: 0 }}>
                Progress ({readyCount}/{segments.length})
              </p>
              <button className="btn btn-solid btn-sm" onClick={handleGenerate} disabled={generating}>
                {generating ? "Generating..." : "Generate All"}
              </button>
            </div>
            <div className="progress-track">
              <div className="progress-fill" style={{ width: `${segments.length ? (readyCount / segments.length) * 100 : 0}%` }} />
            </div>
            {jobError && <div className="error-banner" style={{ marginTop: 12 }}>{jobError}</div>}
          </div>

          <div className="card" style={{ marginTop: 14 }}>
            {segments.map((seg: Segment) => (
              <div key={seg.id} className="segment-row">
                <div className="segment-text">
                  <div className="segment-speaker">{speakerById.get(seg.speaker_id)?.display_name}</div>
                  <div>{seg.original_text}</div>
                  {seg.translated_text && project.mode === "translate" && (
                    <div className="muted" style={{ marginTop: 4 }}>
                      &rarr; {seg.translated_text}
                    </div>
                  )}
                  {seg.error_message && <div style={{ color: "var(--color-danger)", marginTop: 4 }}>{seg.error_message}</div>}
                  <div style={{ marginTop: 6 }}>
                    <StatusBadge status={seg.status} />
                  </div>
                </div>
                <div style={{ display: "flex", flexDirection: "column", gap: 6, alignItems: "flex-end" }}>
                  {seg.status === "ready" && (
                    <audio
                      key={`${seg.id}-${seg.duration_ms}`}
                      controls
                      src={api.segmentAudioUrl(project.id, seg.id, `${seg.duration_ms}`)}
                      style={{ height: 32, width: 140 }}
                    />
                  )}
                  <button
                    className="btn btn-ghost btn-sm"
                    onClick={() => handleRegenerate(seg.id)}
                    disabled={regeneratingId === seg.id}
                  >
                    <RefreshIcon size={14} /> Regenerate
                  </button>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {tab === "export" && (
        <ExportTab project={project} />
      )}

      <button
        className="btn btn-danger btn-block"
        style={{ marginTop: 20 }}
        onClick={async () => {
          if (confirm("Delete this project permanently?")) {
            await api.deleteProject(project.id);
            navigate("/projects");
          }
        }}
      >
        Delete Project
      </button>
    </div>
  );
}

function ExportTab({ project }: { project: Project }) {
  const [playing, setPlaying] = useState(false);
  const [srtPreview, setSrtPreview] = useState<string | null>(null);
  const audioRef = useRef<HTMLAudioElement | null>(null);

  const hasAudio = Boolean(project.final_audio_mp3_path);

  function togglePlay() {
    if (!audioRef.current) return;
    if (playing) {
      audioRef.current.pause();
    } else {
      audioRef.current.play();
    }
    setPlaying(!playing);
  }

  async function loadSrtPreview() {
    const res = await fetch(api.exportUrl(project.id, "subtitles.srt", project.updated_at));
    setSrtPreview(await res.text());
  }

  if (!hasAudio) {
    return (
      <div className="card empty-state">
        <p>No export yet. Run generation from the Generate tab first.</p>
      </div>
    );
  }

  return (
    <div>
      <div className="card">
        <p className="section-title">Conversation Audio</p>
        <div className="audio-player">
          <button className="player-btn" onClick={togglePlay}>
            {playing ? <PauseIcon /> : <PlayIcon />}
          </button>
          <audio
            key={project.updated_at}
            ref={audioRef}
            src={api.exportUrl(project.id, "audio.mp3", project.updated_at)}
            onEnded={() => setPlaying(false)}
            style={{ flex: 1 }}
            controls
          />
        </div>
        <div style={{ display: "flex", gap: 10, marginTop: 14 }}>
          <a className="btn btn-ghost" href={api.exportUrl(project.id, "audio.mp3", project.updated_at)} download>
            <DownloadIcon size={16} /> MP3
          </a>
          <a className="btn btn-ghost" href={api.exportUrl(project.id, "audio.wav", project.updated_at)} download>
            <DownloadIcon size={16} /> WAV
          </a>
        </div>
      </div>

      <div className="card" style={{ marginTop: 14 }}>
        <p className="section-title">Subtitles ({project.subtitle_language.toUpperCase()})</p>
        <div style={{ display: "flex", gap: 10 }}>
          <a className="btn btn-ghost" href={api.exportUrl(project.id, "subtitles.srt", project.updated_at)} download>
            <DownloadIcon size={16} /> Download SRT
          </a>
          <button className="btn btn-ghost" onClick={loadSrtPreview}>
            Preview
          </button>
        </div>
        {srtPreview && (
          <pre style={{ whiteSpace: "pre-wrap", fontSize: 12.5, marginTop: 12, maxHeight: 260, overflowY: "auto" }}>
            {srtPreview}
          </pre>
        )}
      </div>

      <div className="card" style={{ marginTop: 14 }}>
        <p className="section-title">Individual Speakers</p>
        {project.speakers.map((s) => (
          <div key={s.id} className="list-item">
            <div style={{ fontWeight: 600, fontSize: 14 }}>{s.display_name}</div>
            <a
              className="btn btn-ghost btn-sm"
              href={api.speakerStemUrl(project.id, s.id, project.updated_at)}
              download
            >
              <DownloadIcon size={14} /> MP3
            </a>
          </div>
        ))}
      </div>
    </div>
  );
}
