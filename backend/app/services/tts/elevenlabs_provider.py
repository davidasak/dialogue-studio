import asyncio

import requests

from app.core.config import settings
from app.services.tts.base import TTSError, TTSProvider, VoiceInfo

BASE_URL = "https://api.elevenlabs.io"
MODEL_ID = "eleven_multilingual_v2"


def _speed(rate_percent: int) -> float:
    # ElevenLabs' "speed" voice setting only accepts 0.7-1.2.
    return max(0.7, min(1.2, 1.0 + rate_percent / 100))


class ElevenLabsProvider(TTSProvider):
    """Paid TTS backed by ElevenLabs' multilingual voices. Needs an API key.

    ElevenLabs has no pitch control, so pitch_percent is accepted but ignored.
    """

    @property
    def configured(self) -> bool:
        return bool(settings.elevenlabs_api_key)

    def _headers(self) -> dict[str, str]:
        return {"xi-api-key": settings.elevenlabs_api_key}

    async def synthesize(
        self,
        text: str,
        voice_id: str,
        rate_percent: int = 0,
        pitch_percent: int = 0,
    ) -> bytes:
        if not self.configured:
            raise TTSError("ElevenLabs API key is not configured")
        if not text.strip():
            raise TTSError("Cannot synthesize empty text")

        def _call() -> bytes:
            try:
                response = requests.post(
                    f"{BASE_URL}/v1/text-to-speech/{voice_id}",
                    headers={**self._headers(), "Content-Type": "application/json"},
                    json={
                        "text": text,
                        "model_id": MODEL_ID,
                        "voice_settings": {
                            "stability": 0.5,
                            "similarity_boost": 0.75,
                            "speed": _speed(rate_percent),
                        },
                    },
                    timeout=60,
                )
            except requests.RequestException as exc:
                raise TTSError(f"Speech synthesis failed: {exc}") from exc
            if response.status_code == 401:
                raise TTSError("ElevenLabs rejected the API key")
            if not response.ok:
                raise TTSError(f"Speech synthesis failed: {response.status_code} {response.text[:200]}")
            if not response.content:
                raise TTSError(f"No audio returned for voice '{voice_id}'")
            return response.content

        return await asyncio.to_thread(_call)

    async def list_voices(self) -> list[VoiceInfo]:
        if not self.configured:
            return []

        def _call() -> list[VoiceInfo]:
            try:
                response = requests.get(f"{BASE_URL}/v2/voices", headers=self._headers(), timeout=30)
            except requests.RequestException as exc:
                raise TTSError(f"Could not list ElevenLabs voices: {exc}") from exc
            if response.status_code == 401:
                raise TTSError("ElevenLabs rejected the API key")
            if not response.ok:
                raise TTSError(f"Could not list ElevenLabs voices: {response.status_code} {response.text[:200]}")
            voices: list[VoiceInfo] = []
            for v in response.json().get("voices", []):
                labels = v.get("labels") or {}
                voices.append(
                    VoiceInfo(
                        voice_id=v["voice_id"],
                        label=v.get("name", v["voice_id"]),
                        gender=labels.get("gender", "Unknown"),
                        # ElevenLabs voices speak any language via the multilingual
                        # model, so they aren't tied to one language like edge-tts'.
                        language="multi",
                        locale=labels.get("accent", ""),
                    )
                )
            return voices

        return await asyncio.to_thread(_call)
