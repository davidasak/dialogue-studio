import io

from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import StreamingResponse

from app.schemas.voice import VoiceOut, VoicePreviewRequest
from app.services.tts import tts_provider
from app.services.tts.edge_tts_provider import TTSError

router = APIRouter(prefix="/voices", tags=["voices"])

_voice_cache: list[VoiceOut] | None = None


@router.get("", response_model=list[VoiceOut])
async def list_voices(language: str | None = Query(default=None)) -> list[VoiceOut]:
    global _voice_cache
    if _voice_cache is None:
        voices = await tts_provider.list_voices()
        _voice_cache = [VoiceOut(**vars(v)) for v in voices]
    if language:
        return [v for v in _voice_cache if v.language.lower() == language.lower()]
    return _voice_cache


@router.post("/preview")
async def preview_voice(payload: VoicePreviewRequest) -> StreamingResponse:
    try:
        audio = await tts_provider.synthesize(
            payload.text, payload.voice_id, payload.rate_percent, payload.pitch_percent
        )
    except TTSError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    return StreamingResponse(io.BytesIO(audio), media_type="audio/mpeg")
