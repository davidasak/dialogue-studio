import io
import uuid

from fastapi import APIRouter, Depends, HTTPException, Response
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.api.deps import get_project_or_404
from app.core.database import get_db
from app.models import Project, Segment, Speaker
from app.services.audio.pipeline import combine_with_pauses
from app.services.storage import storage_service

router = APIRouter(prefix="/projects/{project_id}/export", tags=["export"])

NO_CACHE_HEADERS = {"Cache-Control": "no-store, no-cache, must-revalidate"}


@router.get("/audio.mp3")
def download_audio_mp3(project: Project = Depends(get_project_or_404)) -> Response:
    if not project.final_audio_mp3_path:
        raise HTTPException(status_code=404, detail="Audio has not been generated yet.")
    return storage_service.response_for(
        project.final_audio_mp3_path, media_type="audio/mpeg", filename=f"{project.title}.mp3"
    )


@router.get("/audio.wav")
def download_audio_wav(project: Project = Depends(get_project_or_404)) -> Response:
    if not project.final_audio_wav_path:
        raise HTTPException(status_code=404, detail="Audio has not been generated yet.")
    return storage_service.response_for(
        project.final_audio_wav_path, media_type="audio/wav", filename=f"{project.title}.wav"
    )


@router.get("/subtitles.srt")
def download_subtitles(project: Project = Depends(get_project_or_404)) -> Response:
    if not project.final_srt_path:
        raise HTTPException(status_code=404, detail="Subtitles have not been generated yet.")
    return storage_service.response_for(
        project.final_srt_path, media_type="application/x-subrip", filename=f"{project.title}.srt"
    )


@router.get("/segments/{segment_id}.mp3")
def download_segment(
    segment_id: uuid.UUID,
    project: Project = Depends(get_project_or_404),
    db: Session = Depends(get_db),
) -> Response:
    segment = db.get(Segment, segment_id)
    if segment is None or segment.project_id != project.id or not segment.audio_path:
        raise HTTPException(status_code=404, detail="Segment audio not found.")
    return storage_service.response_for(segment.audio_path, media_type="audio/mpeg")


@router.get("/speakers/{speaker_id}.mp3")
def download_speaker_stem(
    speaker_id: uuid.UUID,
    project: Project = Depends(get_project_or_404),
    db: Session = Depends(get_db),
) -> StreamingResponse:
    speaker = db.get(Speaker, speaker_id)
    if speaker is None or speaker.project_id != project.id:
        raise HTTPException(status_code=404, detail="Speaker not found.")
    segments = sorted(
        [s for s in speaker.segments if s.audio_path and s.status == "ready"], key=lambda s: s.order_index
    )
    if not segments:
        raise HTTPException(status_code=404, detail="This speaker has no generated audio yet.")
    local_paths = [storage_service.local_path_for_processing(s.audio_path) for s in segments]
    combined = combine_with_pauses(local_paths, project.pause_ms)
    buffer = io.BytesIO()
    combined.export(buffer, format="mp3")
    buffer.seek(0)
    return StreamingResponse(
        buffer,
        media_type="audio/mpeg",
        headers={
            "Content-Disposition": f'attachment; filename="{speaker.display_name}.mp3"',
            **NO_CACHE_HEADERS,
        },
    )
