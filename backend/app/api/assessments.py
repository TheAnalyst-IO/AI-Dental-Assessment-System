"""Image assessment endpoints with real YOLOv8s inference & safe visualization streaming."""
from __future__ import annotations

from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.core.security import resolve_within_directory
from app.database.session import get_db
from app.models import Assessment, Case, UploadedImage
from app.schemas import AssessmentCreate, AssessmentRead
from app.services.ai_service import create_assessment_record

router = APIRouter()


def _serialize_assessment(record: Assessment) -> AssessmentRead:
    payload = AssessmentRead.model_validate(record)
    payload.model_available = record.status == "completed" and record.predictions is not None
    payload.has_visualization = bool(record.annotated_image_path)
    return payload


@router.post("", response_model=AssessmentRead, status_code=status.HTTP_201_CREATED)
def run_assessment(
    payload: AssessmentCreate,
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> AssessmentRead:
    image = db.query(UploadedImage).filter(UploadedImage.id == payload.image_id).first()
    if image is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Uploaded image id={payload.image_id} was not found.",
        )

    if payload.case_id is not None:
        case = db.query(Case).filter(Case.id == payload.case_id).first()
        if case is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Case id={payload.case_id} was not found.",
            )

    record = create_assessment_record(
        db=db,
        settings=settings,
        image=image,
        case_id=payload.case_id,
        confidence_threshold=payload.confidence_threshold,
    )
    return _serialize_assessment(record)


@router.get("", response_model=List[AssessmentRead])
def list_assessments(
    case_id: Optional[int] = Query(default=None),
    db: Session = Depends(get_db),
) -> List[AssessmentRead]:
    query = db.query(Assessment)
    if case_id is not None:
        query = query.filter(Assessment.case_id == case_id)
    return [_serialize_assessment(a) for a in query.order_by(Assessment.created_at.desc()).all()]


@router.get("/{assessment_id}", response_model=AssessmentRead)
def get_assessment(assessment_id: int, db: Session = Depends(get_db)) -> AssessmentRead:
    assessment = db.query(Assessment).filter(Assessment.id == assessment_id).first()
    if assessment is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Assessment not found.")
    return _serialize_assessment(assessment)


@router.get("/{assessment_id}/visualization")
def get_assessment_visualization(
    assessment_id: int,
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> FileResponse:
    """Safely stream annotated prediction image from PREDICTIONS_DIR."""
    assessment = db.query(Assessment).filter(Assessment.id == assessment_id).first()
    if assessment is None or not assessment.annotated_image_path:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Annotated prediction visualization not found for this assessment.",
        )
    try:
        file_path = resolve_within_directory(settings.predictions_dir_path, assessment.annotated_image_path)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid visualization reference.",
        ) from exc
    if not file_path.is_file():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Annotated prediction image file could not be found on disk.",
        )
    return FileResponse(path=str(file_path), media_type="image/jpeg")
