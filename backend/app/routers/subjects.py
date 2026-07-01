from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select

from ..db import get_session
from ..models import Subject
from ..schemas import SubjectCreate, SubjectDetail, SubjectRead, SubjectUpdate
from ..service import chapter_to_read, chapters_for_subject, subject_to_read

router = APIRouter(prefix="/subjects", tags=["subjects"])


@router.get("", response_model=list[SubjectRead])
def list_subjects(session: Session = Depends(get_session)):
    subjects = session.exec(select(Subject).order_by(Subject.created_at)).all()
    return [subject_to_read(session, s) for s in subjects]


@router.post("", response_model=SubjectRead, status_code=201)
def create_subject(payload: SubjectCreate, session: Session = Depends(get_session)):
    if session.exec(select(Subject).where(Subject.name == payload.name)).first():
        raise HTTPException(409, f"Subject {payload.name!r} already exists")
    subject = Subject(name=payload.name, description=payload.description)
    session.add(subject)
    session.commit()
    session.refresh(subject)
    return subject_to_read(session, subject)


@router.get("/{subject_id}", response_model=SubjectDetail)
def get_subject(subject_id: int, session: Session = Depends(get_session)):
    subject = session.get(Subject, subject_id)
    if not subject:
        raise HTTPException(404, "Subject not found")
    base = subject_to_read(session, subject)
    chapters = [chapter_to_read(c) for c in chapters_for_subject(session, subject_id)]
    return SubjectDetail(**base.model_dump(), chapters=chapters)


@router.patch("/{subject_id}", response_model=SubjectRead)
def update_subject(subject_id: int, payload: SubjectUpdate, session: Session = Depends(get_session)):
    subject = session.get(Subject, subject_id)
    if not subject:
        raise HTTPException(404, "Subject not found")
    if payload.name is not None:
        subject.name = payload.name
    if payload.description is not None:
        subject.description = payload.description
    session.add(subject)
    session.commit()
    session.refresh(subject)
    return subject_to_read(session, subject)


@router.delete("/{subject_id}", status_code=204)
def delete_subject(subject_id: int, session: Session = Depends(get_session)):
    subject = session.get(Subject, subject_id)
    if not subject:
        raise HTTPException(404, "Subject not found")
    for chapter in chapters_for_subject(session, subject_id):
        session.delete(chapter)
    session.delete(subject)
    session.commit()
