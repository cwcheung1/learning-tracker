"""Request/response shapes that aren't 1:1 with a DB table."""

from datetime import datetime

from pydantic import BaseModel

from .models import ChapterStatus


class SubjectCreate(BaseModel):
    name: str
    description: str | None = None


class SubjectUpdate(BaseModel):
    name: str | None = None
    description: str | None = None


class ChapterCreate(BaseModel):
    number: int
    title: str
    description: str | None = None
    percent: int = 0


class ChapterUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    percent: int | None = None


class ChapterRead(BaseModel):
    id: int
    subject_id: int
    number: int
    title: str
    description: str | None
    percent: int
    status: ChapterStatus
    updated_at: datetime


class SubjectRead(BaseModel):
    id: int
    name: str
    description: str | None
    created_at: datetime
    chapters_total: int
    chapters_done: int
    progress_percent: float


class SubjectDetail(SubjectRead):
    chapters: list[ChapterRead]


class ProgressSummary(BaseModel):
    subjects_count: int
    chapters_total: int
    chapters_done: int
    overall_percent: float
    total_xp: int


class EventRead(BaseModel):
    id: int
    subject_id: int
    subject_name: str
    chapter_id: int
    chapter_title: str
    old_percent: int
    new_percent: int
    xp_awarded: int
    created_at: datetime
