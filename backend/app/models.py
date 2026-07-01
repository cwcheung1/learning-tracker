"""Database models (SQLModel — one class is both the ORM table and the Pydantic schema).

Three tables:
- Subject: something you've registered to learn (e.g. "Google ADK").
- Chapter: one milestone within a subject's roadmap. `percent` (0-100) is the
  single source of truth for progress; `status` is derived from it, never
  stored, so it can't drift out of sync.
- Event: an append-only log written whenever a chapter's percent changes.
  This is what the habits app polls (`GET /events?since=`) to award XP for
  progress made since it last checked, without double-counting.
"""

from datetime import datetime, timezone
from enum import Enum

from sqlmodel import Field, SQLModel


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class ChapterStatus(str, Enum):
    not_started = "not_started"
    in_progress = "in_progress"
    done = "done"


def status_for_percent(percent: int) -> ChapterStatus:
    if percent <= 0:
        return ChapterStatus.not_started
    if percent >= 100:
        return ChapterStatus.done
    return ChapterStatus.in_progress


class Subject(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(index=True, unique=True)
    description: str | None = None
    created_at: datetime = Field(default_factory=_utcnow)


class Chapter(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    subject_id: int = Field(foreign_key="subject.id", index=True)
    number: int
    title: str
    description: str | None = None
    percent: int = Field(default=0, ge=0, le=100)
    updated_at: datetime = Field(default_factory=_utcnow)


class Event(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    subject_id: int = Field(foreign_key="subject.id", index=True)
    chapter_id: int = Field(foreign_key="chapter.id", index=True)
    old_percent: int
    new_percent: int
    xp_awarded: int
    created_at: datetime = Field(default_factory=_utcnow, index=True)
