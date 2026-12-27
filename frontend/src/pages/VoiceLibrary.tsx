import { useEffect, useMemo, useState } from "react";
import { api } from "../api/client";
import { toVoiceLanguage } from "../api/languageVoiceMap";
import { SUPPORTED_LANGUAGES } from "../api/types";
import type { Voice } from "../api/types";
import { VoicePreviewButton } from "../components/VoicePreviewButton";

export function VoiceLibrary() {
  const [voices, setVoices] = useState<Voice[] | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [language, setLanguage] = useState("en");
  const [query, setQuery] = useState("");

  useEffect(() => {
    setVoices(null);
    api
      .listVoices(toVoiceLanguage(language))
      .then(setVoices)
      .catch((e) => setError(e.message));
  }, [language]);

  const filtered = useMemo(() => {
    if (!voices) return [];
    const q = query.trim().toLowerCase();
    if (!q) return voices;
    return voices.filter((v) => v.label.toLowerCase().includes(q) || v.locale.toLowerCase().includes(q));
  }, [voices, query]);

  return (
    <div>
      <div className="card">
        <div className="field-row">
          <div className="field">
            <label htmlFor="lang">Language</label>
            <select id="lang" value={language} onChange={(e) => setLanguage(e.target.value)}>
              {SUPPORTED_LANGUAGES.map((l) => (
                <option key={l.code} value={l.code}>
                  {l.label}
                </option>
              ))}
            </select>
          </div>
          <div className="field">
            <label htmlFor="search">Search</label>
            <input id="search" type="text" placeholder="Name or locale" value={query} onChange={(e) => setQuery(e.target.value)} />
          </div>
        </div>
      </div>

      <div className="card" style={{ marginTop: 14 }}>
        {error && <p className="muted">Could not load voices: {error}</p>}
        {!error && voices === null && <p className="muted">Loading voices...</p>}
        {voices && filtered.length === 0 && <p className="muted">No voices match.</p>}
        {filtered.map((v) => (
          <div key={v.voice_id} className="list-item">
            <div>
              <div style={{ fontWeight: 600, fontSize: 14 }}>{v.label}</div>
              <div className="muted">
                {v.locale} &middot; {v.gender}
              </div>
            </div>
            <VoicePreviewButton voiceId={v.voice_id} language={language} />
          </div>
        ))}
      </div>
    </div>
  );
}
