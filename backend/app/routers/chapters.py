from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session

from ..db import get_session
from ..models import Chapter, Event, Subject
from ..schemas import ChapterCreate, ChapterRead, ChapterUpdate
from ..service import chapter_to_read

router = APIRouter(tags=["chapters"])


@router.post("/subjects/{subject_id}/chapters", response_model=ChapterRead, status_code=201)
def create_chapter(subject_id: int, payload: ChapterCreate, session: Session = Depends(get_session)):
    if not session.get(Subject, subject_id):
        raise HTTPException(404, "Subject not found")
    chapter = Chapter(subject_id=subject_id, **payload.model_dump())
    session.add(chapter)
    session.commit()
    session.refresh(chapter)
    return chapter_to_read(chapter)


@router.patch("/chapters/{chapter_id}", response_model=ChapterRead)
def update_chapter(chapter_id: int, payload: ChapterUpdate, session: Session = Depends(get_session)):
    chapter = session.get(Chapter, chapter_id)
    if not chapter:
        raise HTTPException(404, "Chapter not found")

    if payload.title is not None:
        chapter.title = payload.title
    if payload.description is not None:
        chapter.description = payload.description

    if payload.percent is not None and payload.percent != chapter.percent:
        old_percent = chapter.percent
        chapter.percent = payload.percent
        session.add(
            Event(
                subject_id=chapter.subject_id,
                chapter_id=chapter.id,
                old_percent=old_percent,
                new_percent=payload.percent,
                # XP only for forward progress — correcting a percent downward
                # (e.g. you overestimated) shouldn't hand back XP already spent.
                xp_awarded=max(0, payload.percent - old_percent),
            )
        )

    chapter.updated_at = datetime.now(timezone.utc)
    session.add(chapter)
    session.commit()
    session.refresh(chapter)
    return chapter_to_read(chapter)


@router.delete("/chapters/{chapter_id}", status_code=204)
def delete_chapter(chapter_id: int, session: Session = Depends(get_session)):
    chapter = session.get(Chapter, chapter_id)
    if not chapter:
        raise HTTPException(404, "Chapter not found")
    session.delete(chapter)
    session.commit()
