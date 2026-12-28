"""PDF report generation, metadata retrieval, and safe download endpoints."""
from __future__ import annotations

from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.database.session import get_db
from app.models import GeneratedReport
from app.schemas import ReportCreate, ReportRead
from app.services.report_service import generate_case_pdf_report, get_report_file_path

router = APIRouter()


@router.post("", response_model=ReportRead, status_code=status.HTTP_201_CREATED)
def create_report(
    payload: ReportCreate,
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> GeneratedReport:
    return generate_case_pdf_report(
        db=db,
        settings=settings,
        case_id=payload.case_id,
        assessment_id=payload.assessment_id,
        include_original_image=payload.include_original_image,
        condition_key=payload.condition_key,
    )


@router.get("", response_model=List[ReportRead])
def list_reports(
    case_id: Optional[int] = Query(default=None),
    db: Session = Depends(get_db),
) -> List[GeneratedReport]:
    query = db.query(GeneratedReport)
    if case_id is not None:
        query = query.filter(GeneratedReport.case_id == case_id)
    return query.order_by(GeneratedReport.generated_at.desc()).all()


@router.get("/{report_id}", response_model=ReportRead)
def get_report(report_id: int, db: Session = Depends(get_db)) -> GeneratedReport:
    report = db.query(GeneratedReport).filter(GeneratedReport.id == report_id).first()
    if report is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Report not found.")
    return report


@router.get("/{report_id}/download")
def download_report(
    report_id: int,
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> FileResponse:
    report = db.query(GeneratedReport).filter(GeneratedReport.id == report_id).first()
    if report is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Report not found.")
    file_path = get_report_file_path(report, settings)
    return FileResponse(
        path=str(file_path),
        media_type="application/pdf",
        filename=report.report_filename,
    )
