"""Case management and case-note REST endpoints."""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy import or_
from sqlalchemy.orm import Session, selectinload

from app.core.constants import CASE_STATUSES
from app.database.session import get_db
from app.models import Case, CaseNote, VirtualDentalCase
from app.schemas import (
    CaseCreate,
    CaseDetailRead,
    CaseNoteCreate,
    CaseNoteRead,
    CaseRead,
    CaseUpdate,
)

router = APIRouter()


def _generate_case_reference() -> str:
    year = datetime.now(timezone.utc).year
    return f"CASE-{year}-{uuid.uuid4().hex[:8].upper()}"


@router.get("", response_model=List[CaseRead])
def list_cases(
    q: Optional[str] = Query(default=None, description="Search title, description, or reference ID."),
    case_status: Optional[str] = Query(default=None, alias="status"),
    db: Session = Depends(get_db),
) -> List[Case]:
    query = db.query(Case)
    if case_status:
        if case_status not in CASE_STATUSES:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid status '{case_status}'. Allowed: {', '.join(CASE_STATUSES)}.",
            )
        query = query.filter(Case.status == case_status)
    if q and q.strip():
        pattern = f"%{q.strip()}%"
        query = query.filter(
            or_(
                Case.title.ilike(pattern),
                Case.description.ilike(pattern),
                Case.case_reference.ilike(pattern),
            )
        )
    return query.order_by(Case.updated_at.desc()).all()


@router.post("", response_model=CaseRead, status_code=status.HTTP_201_CREATED)
def create_case(payload: CaseCreate, db: Session = Depends(get_db)) -> Case:
    if payload.virtual_case_id is not None:
        vc = db.query(VirtualDentalCase).filter(VirtualDentalCase.id == payload.virtual_case_id).first()
        if vc is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Virtual dental case id={payload.virtual_case_id} was not found.",
            )

    case_ref = payload.case_reference.strip() if payload.case_reference else _generate_case_reference()
    if db.query(Case).filter(Case.case_reference == case_ref).first() is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Case reference '{case_ref}' already exists.",
        )

    case = Case(
        case_reference=case_ref,
        title=payload.title.strip(),
        description=payload.description.strip() if payload.description else None,
        status="draft",
        virtual_case_id=payload.virtual_case_id,
    )
    db.add(case)
    db.commit()
    db.refresh(case)
    return case


@router.get("/{case_id}", response_model=CaseDetailRead)
def get_case(case_id: int, db: Session = Depends(get_db)) -> Case:
    case = (
        db.query(Case)
        .options(
            selectinload(Case.virtual_case),
            selectinload(Case.images),
            selectinload(Case.assessments),
            selectinload(Case.notes),
        )
        .filter(Case.id == case_id)
        .first()
    )
    if case is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Case not found.")
    return case


@router.patch("/{case_id}", response_model=CaseRead)
def update_case(case_id: int, payload: CaseUpdate, db: Session = Depends(get_db)) -> Case:
    case = db.query(Case).filter(Case.id == case_id).first()
    if case is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Case not found.")

    if payload.title is not None:
        case.title = payload.title.strip()
    if payload.description is not None:
        case.description = payload.description.strip()
    if payload.status is not None:
        if payload.status not in CASE_STATUSES:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid status '{payload.status}'. Allowed: {', '.join(CASE_STATUSES)}.",
            )
        case.status = payload.status
    if payload.virtual_case_id is not None:
        vc = db.query(VirtualDentalCase).filter(VirtualDentalCase.id == payload.virtual_case_id).first()
        if vc is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Virtual dental case id={payload.virtual_case_id} was not found.",
            )
        case.virtual_case_id = payload.virtual_case_id

    db.commit()
    db.refresh(case)
    return case


@router.delete("/{case_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_case(case_id: int, db: Session = Depends(get_db)) -> Response:
    case = db.query(Case).filter(Case.id == case_id).first()
    if case is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Case not found.")
    db.delete(case)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/{case_id}/notes", response_model=CaseNoteRead, status_code=status.HTTP_201_CREATED)
def add_case_note(case_id: int, payload: CaseNoteCreate, db: Session = Depends(get_db)) -> CaseNote:
    case = db.query(Case).filter(Case.id == case_id).first()
    if case is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Case not found.")
    note = CaseNote(
        case_id=case_id,
        author_label=payload.author_label.strip(),
        note_text=payload.note_text.strip(),
    )
    db.add(note)
    db.commit()
    db.refresh(note)
    return note


@router.delete("/{case_id}/notes/{note_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_case_note(case_id: int, note_id: int, db: Session = Depends(get_db)) -> Response:
    note = db.query(CaseNote).filter(CaseNote.id == note_id, CaseNote.case_id == case_id).first()
    if note is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Case note not found.")
    db.delete(note)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
