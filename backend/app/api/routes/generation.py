import uuid

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_project_or_404
from app.core.database import SessionLocal, get_db
from app.models import GenerationJob, Project, Segment
from app.schemas.job import GenerationJobOut
from app.schemas.project import ProjectOut
from app.services.audio.pipeline import (
    combine_with_pauses,
    export_mp3_bytes,
    export_wav_bytes,
    get_duration_ms,
)
from app.services.storage import storage_service
from app.services.subtitles.srt_builder import build_entries, build_srt
from app.services.translation import translation_provider
from app.services.translation.google_translate import TranslationError
from app.services.tts import tts_provider
from app.services.tts.edge_tts_provider import TTSError

router = APIRouter(tags=["generation"])


def _spoken_text(project: Project, segment: Segment) -> str:
    return segment.translated_text if project.mode == "translate" else segment.original_text


def _subtitle_text(project: Project, segment: Segment) -> str:
    if project.subtitle_language == project.audio_language:
        return _spoken_text(project, segment)
    return segment.original_text


async def _synthesize_segment(project: Project, segment: Segment, db: Session) -> None:
    speaker = segment.speaker
    if project.mode == "translate":
        segment.translated_text = translation_provider.translate(
            segment.original_text, target_language=project.audio_language
        )
    text_to_speak = _spoken_text(project, segment)

    audio_bytes = await tts_provider.synthesize(
        text_to_speak,
        speaker.voice_id,
        speaker.speaking_rate_percent,
        speaker.pitch_percent,
    )
    relative_path = f"{project.id}/segments/{segment.id}.mp3"
    storage_service.save(relative_path, audio_bytes)
    segment.audio_path = relative_path
    segment.duration_ms = get_duration_ms(storage_service.local_path_for_processing(relative_path))
    segment.status = "ready"
    segment.error_message = None
    db.commit()


def _rebuild_final_outputs(project: Project, db: Session) -> None:
    segments = sorted(project.segments, key=lambda s: s.order_index)
    if not segments or any(s.status != "ready" for s in segments):
        return

    local_paths = [storage_service.local_path_for_processing(s.audio_path) for s in segments]
    combined = combine_with_pauses(local_paths, project.pause_ms)

    mp3_key = f"{project.id}/final/conversation.mp3"
    wav_key = f"{project.id}/final/conversation.wav"
    storage_service.save(mp3_key, export_mp3_bytes(combined))
    storage_service.save(wav_key, export_wav_bytes(combined))
    project.final_audio_mp3_path = mp3_key
    project.final_audio_wav_path = wav_key

    entries = build_entries(
        [(s.speaker.display_name, _subtitle_text(project, s), s.duration_ms or 0) for s in segments],
        project.pause_ms,
    )
    srt_text = build_srt(entries, project.include_speaker_names)
    srt_key = f"{project.id}/final/subtitles.srt"
    storage_service.save(srt_key, srt_text.encode("utf-8"))
    project.final_srt_path = srt_key

    db.commit()


async def _run_generation_job(project_id: uuid.UUID, job_id: uuid.UUID) -> None:
    db = SessionLocal()
    try:
        job = db.get(GenerationJob, job_id)
        project = db.get(Project, project_id)
        if job is None or project is None:
            return

        segments = sorted(project.segments, key=lambda s: s.order_index)
        for segment in segments:
            segment.status = "generating"
            segment.error_message = None
            db.commit()
            try:
                await _synthesize_segment(project, segment, db)
                job.completed_segments += 1
                db.commit()
            except (TranslationError, TTSError) as exc:
                segment.status = "error"
                segment.error_message = str(exc)
                job.status = "error"
                job.error_message = f"Segment {segment.order_index + 1} ({segment.speaker.display_name}): {exc}"
                db.commit()
                return

        _rebuild_final_outputs(project, db)
        job.status = "done"
        db.commit()
    finally:
        db.close()


@router.post("/projects/{project_id}/generate", response_model=GenerationJobOut)
def start_generation(
    background_tasks: BackgroundTasks,
    project: Project = Depends(get_project_or_404),
    db: Session = Depends(get_db),
) -> GenerationJob:
    if not project.segments:
        raise HTTPException(status_code=400, detail="This project has no dialogue segments to generate.")
    for speaker in project.speakers:
        if not speaker.voice_id:
            raise HTTPException(
                status_code=400, detail=f"Speaker '{speaker.display_name}' has no voice assigned."
            )

    job = GenerationJob(project_id=project.id, status="running", total_segments=len(project.segments))
    db.add(job)
    db.commit()
    db.refresh(job)

    background_tasks.add_task(_run_generation_job, project.id, job.id)
    return job


@router.get("/projects/{project_id}/jobs/{job_id}", response_model=GenerationJobOut)
def get_job(
    job_id: uuid.UUID,
    project: Project = Depends(get_project_or_404),
    db: Session = Depends(get_db),
) -> GenerationJob:
    job = db.get(GenerationJob, job_id)
    if job is None or job.project_id != project.id:
        raise HTTPException(status_code=404, detail="Job not found")
    return job


@router.get("/projects/{project_id}/jobs", response_model=list[GenerationJobOut])
def list_jobs(project: Project = Depends(get_project_or_404), db: Session = Depends(get_db)) -> list[GenerationJob]:
    return list(db.scalars(select(GenerationJob).where(GenerationJob.project_id == project.id).order_by(GenerationJob.created_at.desc())))


@router.post("/projects/{project_id}/segments/{segment_id}/regenerate", response_model=ProjectOut)
async def regenerate_segment(
    segment_id: uuid.UUID,
    project: Project = Depends(get_project_or_404),
    db: Session = Depends(get_db),
) -> Project:
    segment = db.get(Segment, segment_id)
    if segment is None or segment.project_id != project.id:
        raise HTTPException(status_code=404, detail="Segment not found")
    if not segment.speaker.voice_id:
        raise HTTPException(status_code=400, detail="Assign a voice to this speaker before generating.")

    segment.status = "generating"
    segment.error_message = None
    db.commit()
    try:
        await _synthesize_segment(project, segment, db)
    except (TranslationError, TTSError) as exc:
        segment.status = "error"
        segment.error_message = str(exc)
        db.commit()
        raise HTTPException(status_code=502, detail=str(exc)) from exc

    _rebuild_final_outputs(project, db)
    db.refresh(project)
    return project
