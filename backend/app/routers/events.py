"""The endpoint the habits app polls to award XP for progress made since it last checked.

Events are append-only (written by chapters.update_chapter whenever percent
changes), so `since` + `id` ordering gives a stable, non-repeating feed: the
caller passes the `created_at` of the last event it saw and gets back only
what's new. No auth — trusted local network only (see README).
"""

from datetime import datetime

from fastapi import APIRouter, Depends, Query
from sqlmodel import Session, select

from ..db import get_session
from ..models import Chapter, Event, Subject
from ..schemas import EventRead

router = APIRouter(prefix="/events", tags=["events"])


@router.get("", response_model=list[EventRead])
def list_events(
    since: datetime | None = Query(None, description="Only events after this ISO timestamp"),
    limit: int = Query(100, le=1000),
    session: Session = Depends(get_session),
):
    statement = (
        select(Event, Subject.name, Chapter.title)
        .join(Subject, Subject.id == Event.subject_id)
        .join(Chapter, Chapter.id == Event.chapter_id)
    )
    if since is not None:
        statement = statement.where(Event.created_at > since)
    statement = statement.order_by(Event.created_at).limit(limit)

    rows = session.exec(statement).all()
    return [
        EventRead(
            id=event.id,
            subject_id=event.subject_id,
            subject_name=subject_name,
            chapter_id=event.chapter_id,
            chapter_title=chapter_title,
            old_percent=event.old_percent,
            new_percent=event.new_percent,
            xp_awarded=event.xp_awarded,
            created_at=event.created_at,
        )
        for event, subject_name, chapter_title in rows
    ]
