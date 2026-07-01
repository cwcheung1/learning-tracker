"""Shared helpers for turning ORM rows into response schemas."""

from sqlmodel import Session, select

from .models import Chapter, Subject, status_for_percent
from .schemas import ChapterRead, SubjectRead


def chapter_to_read(chapter: Chapter) -> ChapterRead:
    return ChapterRead(
        id=chapter.id,
        subject_id=chapter.subject_id,
        number=chapter.number,
        title=chapter.title,
        description=chapter.description,
        percent=chapter.percent,
        status=status_for_percent(chapter.percent),
        updated_at=chapter.updated_at,
    )


def chapters_for_subject(session: Session, subject_id: int) -> list[Chapter]:
    statement = select(Chapter).where(Chapter.subject_id == subject_id).order_by(Chapter.number)
    return list(session.exec(statement))


def subject_to_read(session: Session, subject: Subject) -> SubjectRead:
    chapters = chapters_for_subject(session, subject.id)
    total = len(chapters)
    done = sum(1 for c in chapters if c.percent >= 100)
    progress = sum(c.percent for c in chapters) / total if total else 0.0
    return SubjectRead(
        id=subject.id,
        name=subject.name,
        description=subject.description,
        created_at=subject.created_at,
        chapters_total=total,
        chapters_done=done,
        progress_percent=round(progress, 1),
    )
