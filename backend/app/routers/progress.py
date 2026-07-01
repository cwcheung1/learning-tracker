from fastapi import APIRouter, Depends
from sqlmodel import Session, func, select

from ..db import get_session
from ..models import Chapter, Event, Subject
from ..schemas import ProgressSummary

router = APIRouter(prefix="/progress", tags=["progress"])


@router.get("/summary", response_model=ProgressSummary)
def summary(session: Session = Depends(get_session)):
    subjects_count = session.exec(select(func.count()).select_from(Subject)).one()
    chapters = session.exec(select(Chapter)).all()
    chapters_total = len(chapters)
    chapters_done = sum(1 for c in chapters if c.percent >= 100)
    overall_percent = (sum(c.percent for c in chapters) / chapters_total) if chapters_total else 0.0
    total_xp = session.exec(select(func.coalesce(func.sum(Event.xp_awarded), 0))).one()

    return ProgressSummary(
        subjects_count=subjects_count,
        chapters_total=chapters_total,
        chapters_done=chapters_done,
        overall_percent=round(overall_percent, 1),
        total_xp=int(total_xp),
    )
