import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_project_or_404
from app.core.database import get_db
from app.models import Project, Segment, Speaker
from app.schemas.project import ProjectCreate, ProjectOut, ProjectSettingsUpdate, ProjectSummary
from app.schemas.segment import SegmentUpdate
from app.schemas.speaker import SpeakerCreate, SpeakerUpdate
from app.services.parsing.dialogue_parser import parse_dialogue
from app.services.tts.default_voices import default_voice_for

router = APIRouter(prefix="/projects", tags=["projects"])


@router.post("", response_model=ProjectOut)
def create_project(payload: ProjectCreate, db: Session = Depends(get_db)) -> Project:
    parsed = parse_dialogue(payload.original_script)
    if not parsed.segments:
        raise HTTPException(
            status_code=400,
            detail="Could not detect any 'Speaker: line' dialogue in the pasted script.",
        )

    project = Project(
        title=payload.title or "Untitled Dialogue",
        original_script=payload.original_script,
        audio_language="en",
        subtitle_language="en",
        mode="preserve",
        include_speaker_names=parsed.has_explicit_speakers,
    )
    db.add(project)
    db.flush()

    speaker_by_name: dict[str, Speaker] = {}
    for i, name in enumerate(parsed.speaker_names):
        voice_id, gender = default_voice_for(project.audio_language, i)
        speaker = Speaker(
            project_id=project.id,
            display_name=name,
            order_index=i,
            voice_id=voice_id,
            voice_label=voice_id,
            voice_gender=gender,
        )
        db.add(speaker)
        db.flush()
        speaker_by_name[name] = speaker

    for seg in parsed.segments:
        db.add(
            Segment(
                project_id=project.id,
                speaker_id=speaker_by_name[seg.speaker_name].id,
                order_index=seg.order_index,
                original_text=seg.text,
                status="pending",
            )
        )

    db.commit()
    db.refresh(project)
    return project


@router.get("", response_model=list[ProjectSummary])
def list_projects(db: Session = Depends(get_db)) -> list[Project]:
    return list(db.scalars(select(Project).order_by(Project.updated_at.desc())))


@router.get("/{project_id}", response_model=ProjectOut)
def get_project(project: Project = Depends(get_project_or_404)) -> Project:
    return project


@router.patch("/{project_id}", response_model=ProjectOut)
def update_project_settings(
    payload: ProjectSettingsUpdate,
    project: Project = Depends(get_project_or_404),
    db: Session = Depends(get_db),
) -> Project:
    changed = payload.model_dump(exclude_unset=True)
    for field, value in changed.items():
        setattr(project, field, value)

    # A voice whose language doesn't match the spoken text produces no audio at
    # all (edge-tts silently rejects the mismatch), so re-pin every speaker to a
    # default voice in the new audio language whenever translate mode is active.
    language_changed = "audio_language" in changed or "mode" in changed
    if language_changed and project.mode == "translate":
        for i, speaker in enumerate(project.speakers):
            voice_id, gender = default_voice_for(project.audio_language, i)
            speaker.voice_id = voice_id
            speaker.voice_label = voice_id
            speaker.voice_gender = gender

    db.commit()
    db.refresh(project)
    return project


@router.delete("/{project_id}", status_code=204)
def delete_project(project: Project = Depends(get_project_or_404), db: Session = Depends(get_db)) -> None:
    db.delete(project)
    db.commit()


@router.post("/{project_id}/speakers", response_model=ProjectOut)
def add_speaker(
    payload: SpeakerCreate,
    project: Project = Depends(get_project_or_404),
    db: Session = Depends(get_db),
) -> Project:
    next_index = len(project.speakers)
    voice_id, gender = default_voice_for(project.audio_language, next_index)
    db.add(
        Speaker(
            project_id=project.id,
            display_name=payload.display_name,
            order_index=next_index,
            voice_id=voice_id,
            voice_label=voice_id,
            voice_gender=gender,
        )
    )
    db.commit()
    db.refresh(project)
    return project


@router.patch("/{project_id}/speakers/{speaker_id}", response_model=ProjectOut)
def update_speaker(
    speaker_id: uuid.UUID,
    payload: SpeakerUpdate,
    project: Project = Depends(get_project_or_404),
    db: Session = Depends(get_db),
) -> Project:
    speaker = db.get(Speaker, speaker_id)
    if speaker is None or speaker.project_id != project.id:
        raise HTTPException(status_code=404, detail="Speaker not found")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(speaker, field, value)
    db.commit()
    db.refresh(project)
    return project


@router.delete("/{project_id}/speakers/{speaker_id}", response_model=ProjectOut)
def remove_speaker(
    speaker_id: uuid.UUID,
    project: Project = Depends(get_project_or_404),
    db: Session = Depends(get_db),
) -> Project:
    speaker = db.get(Speaker, speaker_id)
    if speaker is None or speaker.project_id != project.id:
        raise HTTPException(status_code=404, detail="Speaker not found")
    for segment in list(speaker.segments):
        db.delete(segment)
    db.delete(speaker)
    db.commit()
    db.refresh(project)
    return project


@router.patch("/{project_id}/segments/{segment_id}", response_model=ProjectOut)
def update_segment(
    segment_id: uuid.UUID,
    payload: SegmentUpdate,
    project: Project = Depends(get_project_or_404),
    db: Session = Depends(get_db),
) -> Project:
    segment = db.get(Segment, segment_id)
    if segment is None or segment.project_id != project.id:
        raise HTTPException(status_code=404, detail="Segment not found")
    changed = payload.model_dump(exclude_unset=True)
    for field, value in changed.items():
        setattr(segment, field, value)
    if changed:
        # text or speaker changed -> stale audio must be regenerated
        segment.status = "pending"
        segment.audio_path = None
        segment.duration_ms = None
        segment.translated_text = None
    db.commit()
    db.refresh(project)
    return project
