import { useState } from "react";
import { useThemeStore } from "../store/useThemeStore";
import { MoonIcon, SunIcon } from "../layout/icons";
import { api, getApiBaseUrl, getBuiltInApiBaseUrl, setApiBaseUrl } from "../api/client";

export function Settings() {
  const { theme, toggle } = useThemeStore();
  const [serverUrl, setServerUrl] = useState(getApiBaseUrl());
  const [status, setStatus] = useState<"idle" | "checking" | "ok" | "fail">("idle");

  async function testAndSave() {
    setStatus("checking");
    const ok = await api.checkHealth(serverUrl);
    if (ok) {
      setApiBaseUrl(serverUrl);
      setStatus("ok");
    } else {
      setStatus("fail");
    }
  }

  function resetToBuiltIn() {
    const builtIn = getBuiltInApiBaseUrl();
    setApiBaseUrl("");
    setServerUrl(builtIn);
    setStatus("idle");
  }

  return (
    <div className="card">
      <p className="section-title">Server connection</p>
      <p className="muted" style={{ marginBottom: 10 }}>
        This app talks to a backend running on your PC over Wi-Fi. If your PC's network address
        changes, update it here instead of reinstalling the app.
      </p>
      <div className="field">
        <label htmlFor="server-url">Backend address</label>
        <input
          id="server-url"
          type="text"
          value={serverUrl}
          onChange={(e) => {
            setServerUrl(e.target.value);
            setStatus("idle");
          }}
          placeholder="http://192.168.1.23:8000"
        />
      </div>
      <div style={{ display: "flex", gap: 8, marginTop: 10 }}>
        <button className="btn btn-solid" onClick={testAndSave} disabled={status === "checking"}>
          {status === "checking" ? "Checking…" : "Test & Save"}
        </button>
        <button className="btn btn-ghost" onClick={resetToBuiltIn}>
          Reset to default
        </button>
      </div>
      {status === "ok" && <p style={{ color: "var(--color-accent)", marginTop: 8 }}>Connected and saved.</p>}
      {status === "fail" && (
        <p style={{ color: "var(--color-danger)", marginTop: 8 }}>
          Couldn't reach that address. Check the PC's IP and that both devices are on the same Wi-Fi.
        </p>
      )}

      <p className="section-title" style={{ marginTop: 20 }}>
        Appearance
      </p>
      <div className="list-item">
        <div>
          <div style={{ fontWeight: 600, fontSize: 14 }}>Theme</div>
          <div className="muted">{theme === "dark" ? "Dark" : "Light"} mode</div>
        </div>
        <button className="icon-btn" onClick={toggle} aria-label="Toggle theme">
          {theme === "dark" ? <SunIcon /> : <MoonIcon />}
        </button>
      </div>

      <p className="section-title" style={{ marginTop: 20 }}>
        About
      </p>
      <p className="muted">
        Translation is powered by a free Google Translate backend. Text-to-speech uses free Microsoft Edge
        neural voices. Both run on the backend only &mdash; no API keys are ever sent to this app.
      </p>
    </div>
  );
}
