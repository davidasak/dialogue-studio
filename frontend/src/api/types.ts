export interface Speaker {
  id: string;
  display_name: string;
  order_index: number;
  tts_provider: string;
  voice_id: string | null;
  voice_label: string | null;
  voice_gender: string | null;
  speaking_rate_percent: number;
  pitch_percent: number;
  style: string | null;
}

export type SegmentStatus = "pending" | "generating" | "ready" | "error";

export interface Segment {
  id: string;
  speaker_id: string;
  order_index: number;
  original_text: string;
  translated_text: string | null;
  duration_ms: number | null;
  status: SegmentStatus;
  error_message: string | null;
}

export type DialogueMode = "translate" | "preserve";

export interface ProjectSummary {
  id: string;
  title: string;
  audio_language: string;
  subtitle_language: string;
  mode: DialogueMode;
  created_at: string;
  updated_at: string;
}

export interface Project extends ProjectSummary {
  original_script: string;
  pause_ms: number;
  include_speaker_names: boolean;
  final_audio_mp3_path: string | null;
  final_audio_wav_path: string | null;
  final_srt_path: string | null;
  speakers: Speaker[];
  segments: Segment[];
}

export interface Voice {
  voice_id: string;
  label: string;
  gender: string;
  language: string;
  locale: string;
}

export interface TTSProviderInfo {
  id: string;
  label: string;
  configured: boolean;
}

export type JobStatus = "pending" | "running" | "done" | "error";

export interface GenerationJob {
  id: string;
  status: JobStatus;
  total_segments: number;
  completed_segments: number;
  error_message: string | null;
}

export const SUPPORTED_LANGUAGES: { code: string; label: string }[] = [
  { code: "en", label: "English" },
  { code: "ja", label: "Japanese" },
  { code: "fr", label: "French" },
  { code: "es", label: "Spanish" },
  { code: "de", label: "German" },
  { code: "zh-CN", label: "Chinese" },
  { code: "ko", label: "Korean" },
  { code: "pt", label: "Portuguese" },
  { code: "ar", label: "Arabic" },
];
