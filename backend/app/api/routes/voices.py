import io

from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import StreamingResponse

from app.schemas.voice import ProviderOut, VoiceOut, VoicePreviewRequest
from app.services.tts import DEFAULT_TTS_PROVIDER, TTSError, get_tts_provider, tts_providers

router = APIRouter(prefix="/voices", tags=["voices"])

PROVIDER_LABELS = {"edge": "Microsoft Edge (free)", "elevenlabs": "ElevenLabs"}

_voice_cache: dict[str, list[VoiceOut]] = {}


@router.get("/providers", response_model=list[ProviderOut])
def list_providers() -> list[ProviderOut]:
    return [
        ProviderOut(id=provider_id, label=PROVIDER_LABELS.get(provider_id, provider_id), configured=provider.configured)
        for provider_id, provider in tts_providers.items()
    ]


@router.get("", response_model=list[VoiceOut])
async def list_voices(
    language: str | None = Query(default=None),
    provider: str = Query(default=DEFAULT_TTS_PROVIDER),
) -> list[VoiceOut]:
    if provider not in _voice_cache:
        try:
            voices = await get_tts_provider(provider).list_voices()
        except TTSError as exc:
            raise HTTPException(status_code=502, detail=str(exc)) from exc
        _voice_cache[provider] = [VoiceOut(**vars(v)) for v in voices]
    voices_out = _voice_cache[provider]
    # Providers like ElevenLabs speak any language via one multilingual model,
    # so their voices aren't filtered by the dialogue's chosen language.
    if language and any(v.language != "multi" for v in voices_out):
        return [v for v in voices_out if v.language.lower() == language.lower()]
    return voices_out


@router.post("/preview")
async def preview_voice(payload: VoicePreviewRequest) -> StreamingResponse:
    try:
        audio = await get_tts_provider(payload.provider).synthesize(
            payload.text, payload.voice_id, payload.rate_percent, payload.pitch_percent
        )
    except TTSError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    return StreamingResponse(io.BytesIO(audio), media_type="audio/mpeg")
