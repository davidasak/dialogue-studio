import { useRef, useState } from "react";
import { api } from "../api/client";
import { PauseIcon, PlayIcon } from "../layout/icons";

const SAMPLE_TEXT: Record<string, string> = {
  en: "Hello, this is a preview of my voice.",
  ja: "こんにちは、これは私の声のサンプルです。",
  fr: "Bonjour, voici un aperçu de ma voix.",
  es: "Hola, esta es una muestra de mi voz.",
  de: "Hallo, das ist eine Vorschau meiner Stimme.",
  zh: "你好，这是我的声音示例。",
  ko: "안녕하세요, 제 목소리 샘플입니다.",
  pt: "Olá, esta é uma amostra da minha voz.",
  ar: "مرحباً، هذه معاينة لصوتي.",
};

export function VoicePreviewButton({
  voiceId,
  provider = "edge",
  language,
  ratePercent = 0,
  pitchPercent = 0,
}: {
  voiceId: string;
  provider?: string;
  language: string;
  ratePercent?: number;
  pitchPercent?: number;
}) {
  const [loading, setLoading] = useState(false);
  const [playing, setPlaying] = useState(false);
  const audioRef = useRef<HTMLAudioElement | null>(null);

  async function handleClick() {
    if (playing && audioRef.current) {
      audioRef.current.pause();
      setPlaying(false);
      return;
    }
    setLoading(true);
    try {
      const text = SAMPLE_TEXT[language] ?? SAMPLE_TEXT.en;
      const blob = await api.previewVoice(text, voiceId, provider, ratePercent, pitchPercent);
      const url = URL.createObjectURL(blob);
      const audio = new Audio(url);
      audioRef.current = audio;
      audio.onended = () => setPlaying(false);
      await audio.play();
      setPlaying(true);
    } catch {
      /* surfaced via disabled state below, keep UI quiet for a quick preview action */
    } finally {
      setLoading(false);
    }
  }

  return (
    <button className="icon-btn" onClick={handleClick} disabled={loading} aria-label="Preview voice">
      {loading ? <span className="spinner" /> : playing ? <PauseIcon size={16} /> : <PlayIcon size={16} />}
    </button>
  );
}
