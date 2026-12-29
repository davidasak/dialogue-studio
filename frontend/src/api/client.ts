import type { GenerationJob, Project, ProjectSummary, TTSProviderInfo, Voice } from "./types";

const STORAGE_KEY = "dialogue-studio:api-base-url";
const BUILT_IN_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000";

function readStoredUrl(): string | null {
  try {
    return localStorage.getItem(STORAGE_KEY);
  } catch {
    return null;
  }
}

let BASE_URL = readStoredUrl() || BUILT_IN_URL;

export function getApiBaseUrl(): string {
  return BASE_URL;
}

export function setApiBaseUrl(url: string): void {
  const trimmed = url.trim().replace(/\/+$/, "");
  BASE_URL = trimmed || BUILT_IN_URL;
  try {
    if (trimmed) localStorage.setItem(STORAGE_KEY, trimmed);
    else localStorage.removeItem(STORAGE_KEY);
  } catch {
    /* ignore (private browsing, etc.) */
  }
}

export function getBuiltInApiBaseUrl(): string {
  return BUILT_IN_URL;
}

export class ApiError extends Error {
  status: number;

  constructor(message: string, status: number) {
    super(message);
    this.status = status;
  }
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const res = await fetch(`${BASE_URL}${path}`, {
    ...options,
    headers: { "Content-Type": "application/json", ...options.headers },
  });
  if (!res.ok) {
    let detail = res.statusText;
    try {
      const body = await res.json();
      detail = body.detail ?? detail;
    } catch {
      /* ignore */
    }
    throw new ApiError(detail, res.status);
  }
  if (res.status === 204) return undefined as T;
  return res.json() as Promise<T>;
}

export const api = {
  createProject: (title: string, original_script: string) =>
    request<Project>("/projects", { method: "POST", body: JSON.stringify({ title, original_script }) }),

  listProjects: () => request<ProjectSummary[]>("/projects"),

  getProject: (id: string) => request<Project>(`/projects/${id}`),

  updateProjectSettings: (id: string, payload: Partial<Project>) =>
    request<Project>(`/projects/${id}`, { method: "PATCH", body: JSON.stringify(payload) }),

  deleteProject: (id: string) => request<void>(`/projects/${id}`, { method: "DELETE" }),

  addSpeaker: (projectId: string, display_name: string) =>
    request<Project>(`/projects/${projectId}/speakers`, {
      method: "POST",
      body: JSON.stringify({ display_name }),
    }),

  updateSpeaker: (projectId: string, speakerId: string, payload: Record<string, unknown>) =>
    request<Project>(`/projects/${projectId}/speakers/${speakerId}`, {
      method: "PATCH",
      body: JSON.stringify(payload),
    }),

  removeSpeaker: (projectId: string, speakerId: string) =>
    request<Project>(`/projects/${projectId}/speakers/${speakerId}`, { method: "DELETE" }),

  updateSegment: (projectId: string, segmentId: string, payload: Record<string, unknown>) =>
    request<Project>(`/projects/${projectId}/segments/${segmentId}`, {
      method: "PATCH",
      body: JSON.stringify(payload),
    }),

  listProviders: () => request<TTSProviderInfo[]>("/voices/providers"),

  listVoices: (language?: string, provider = "edge") => {
    const params = new URLSearchParams({ provider });
    if (language) params.set("language", language);
    return request<Voice[]>(`/voices?${params.toString()}`);
  },

  previewVoiceUrl: () => `${BASE_URL}/voices/preview`,

  previewVoice: async (
    text: string,
    voice_id: string,
    provider = "edge",
    rate_percent = 0,
    pitch_percent = 0,
  ) => {
    const res = await fetch(`${BASE_URL}/voices/preview`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text, voice_id, provider, rate_percent, pitch_percent }),
    });
    if (!res.ok) throw new ApiError("Voice preview failed", res.status);
    return res.blob();
  },

  startGeneration: (projectId: string) =>
    request<GenerationJob>(`/projects/${projectId}/generate`, { method: "POST" }),

  getJob: (projectId: string, jobId: string) =>
    request<GenerationJob>(`/projects/${projectId}/jobs/${jobId}`),

  regenerateSegment: (projectId: string, segmentId: string) =>
    request<Project>(`/projects/${projectId}/segments/${segmentId}/regenerate`, { method: "POST" }),

  exportUrl: (projectId: string, kind: "audio.mp3" | "audio.wav" | "subtitles.srt", version?: string) =>
    `${BASE_URL}/projects/${projectId}/export/${kind}${version ? `?v=${encodeURIComponent(version)}` : ""}`,

  segmentAudioUrl: (projectId: string, segmentId: string, version?: string) =>
    `${BASE_URL}/projects/${projectId}/export/segments/${segmentId}.mp3${version ? `?v=${encodeURIComponent(version)}` : ""}`,

  speakerStemUrl: (projectId: string, speakerId: string, version?: string) =>
    `${BASE_URL}/projects/${projectId}/export/speakers/${speakerId}.mp3${version ? `?v=${encodeURIComponent(version)}` : ""}`,

  checkHealth: async (url?: string): Promise<boolean> => {
    try {
      const res = await fetch(`${(url ?? BASE_URL).replace(/\/+$/, "")}/health`);
      return res.ok;
    } catch {
      return false;
    }
  },
};
