import { useEffect, useState } from "react";
import { api } from "../api/client";
import { toVoiceLanguage } from "../api/languageVoiceMap";
import { SUPPORTED_LANGUAGES } from "../api/types";
import type { Speaker, TTSProviderInfo, Voice } from "../api/types";
import { TrashIcon } from "../layout/icons";
import { VoicePreviewButton } from "./VoicePreviewButton";

const COLORS = ["#6d5efc", "#17c3a2", "#f59e0b", "#e5484d", "#3b82f6", "#ec4899"];

function colorFor(index: number) {
  return COLORS[index % COLORS.length];
}

export function SpeakerCard({
  speaker,
  index,
  defaultLanguage,
  providers,
  onUpdate,
  onRemove,
}: {
  speaker: Speaker;
  index: number;
  defaultLanguage: string;
  providers: TTSProviderInfo[];
  onUpdate: (payload: Record<string, unknown>) => void;
  onRemove: () => void;
}) {
  const [voiceLanguage, setVoiceLanguage] = useState(() =>
    speaker.voice_id ? speaker.voice_id.split("-").slice(0, 1)[0].toLowerCase() : toVoiceLanguage(defaultLanguage),
  );
  const [voices, setVoices] = useState<Voice[] | null>(null);
  const [name, setName] = useState(speaker.display_name);
  const provider = speaker.tts_provider || "edge";

  useEffect(() => {
    setVoices(null);
    api.listVoices(voiceLanguage, provider).then(setVoices).catch(() => setVoices([]));
  }, [voiceLanguage, provider]);

  function handleProviderChange(nextProvider: string) {
    // Voice ids aren't shared between providers, so the old selection no longer applies.
    onUpdate({ tts_provider: nextProvider, voice_id: null, voice_label: null, voice_gender: null });
  }

  function handleVoiceChange(voiceId: string) {
    const voice = voices?.find((v) => v.voice_id === voiceId);
    onUpdate({ voice_id: voiceId, voice_label: voice?.label ?? voiceId, voice_gender: voice?.gender ?? null });
  }

  return (
    <div className="card speaker-card">
      <div className="speaker-card-header">
        <div style={{ display: "flex", alignItems: "center", gap: 10, flex: 1 }}>
          <div className="avatar" style={{ background: colorFor(index) }}>
            {speaker.display_name.slice(0, 1).toUpperCase()}
          </div>
          <input
            className="speaker-name-input"
            value={name}
            onChange={(e) => setName(e.target.value)}
            onBlur={() => name.trim() && name !== speaker.display_name && onUpdate({ display_name: name.trim() })}
          />
        </div>
        <button className="icon-btn" onClick={onRemove} aria-label="Remove speaker">
          <TrashIcon size={16} />
        </button>
      </div>

      <div className="field-row">
        <div className="field">
          <label>Voice provider</label>
          <select value={provider} onChange={(e) => handleProviderChange(e.target.value)}>
            {providers.map((p) => (
              <option key={p.id} value={p.id} disabled={!p.configured}>
                {p.label}
                {!p.configured ? " (needs API key)" : ""}
              </option>
            ))}
          </select>
        </div>
        {provider === "edge" && (
          <div className="field">
            <label>Voice language</label>
            <select value={voiceLanguage} onChange={(e) => setVoiceLanguage(e.target.value)}>
              {SUPPORTED_LANGUAGES.map((l) => (
                <option key={l.code} value={toVoiceLanguage(l.code)}>
                  {l.label}
                </option>
              ))}
            </select>
          </div>
        )}
      </div>

      <div className="field">
        <label>Voice</label>
        <div style={{ display: "flex", gap: 8 }}>
          <select
            value={speaker.voice_id ?? ""}
            onChange={(e) => handleVoiceChange(e.target.value)}
            disabled={!voices}
          >
            {!voices && <option>Loading...</option>}
            {voices?.length === 0 && <option>No voices available</option>}
            {voices?.map((v) => (
              <option key={v.voice_id} value={v.voice_id}>
                {v.label} ({v.gender})
              </option>
            ))}
          </select>
          {speaker.voice_id && (
            <VoicePreviewButton
              voiceId={speaker.voice_id}
              provider={provider}
              language={voiceLanguage}
              ratePercent={speaker.speaking_rate_percent}
            />
          )}
        </div>
      </div>

      <div className="field">
        <label>Speaking speed ({speaker.speaking_rate_percent > 0 ? "+" : ""}{speaker.speaking_rate_percent}%)</label>
        <input
          type="range"
          min={-30}
          max={30}
          step={5}
          value={speaker.speaking_rate_percent}
          onChange={(e) => onUpdate({ speaking_rate_percent: Number(e.target.value) })}
        />
      </div>
    </div>
  );
}
