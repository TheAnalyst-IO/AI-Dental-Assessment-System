"""Health, AI model availability, and real-time dashboard summary endpoints."""
from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.core.constants import CLINICAL_DISCLAIMER, PHASE7_MODEL_METADATA
from app.database.session import get_db
from app.models import Assessment, Case, GeneratedReport, UploadedImage, VirtualDentalCase
from app.schemas import DashboardSummaryRead, HealthRead, ModelMetricsRead, ModelStatusRead
from app.services.ai_service import get_model_status
from app.services.model_service import model_service

router = APIRouter()


@router.get("/health", response_model=HealthRead)
def health_check(
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> HealthRead:
    db_ok = True
    try:
        db.execute(text("SELECT 1"))
    except Exception:
        db_ok = False

    model_status = get_model_status(db, settings)
    return HealthRead(
        status="ok" if db_ok else "degraded",
        app_name=settings.app_name,
        version=settings.app_version,
        environment=settings.app_env,
        database_connected=db_ok,
        ai_model_available=model_status.available,
        disclaimer=CLINICAL_DISCLAIMER,
    )


@router.get("/models/status", response_model=ModelStatusRead)
def model_status(
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> ModelStatusRead:
    return get_model_status(db, settings)


@router.get("/models/metrics", response_model=ModelMetricsRead)
def model_metrics() -> ModelMetricsRead:
    """Return verified Phase 7 test evaluation metrics (unmodified)."""
    return ModelMetricsRead(
        model_name=PHASE7_MODEL_METADATA["model_name"],
        model_version=PHASE7_MODEL_METADATA["model_version"],
        architecture=PHASE7_MODEL_METADATA["architecture"],
        framework=PHASE7_MODEL_METADATA["framework"],
        license=PHASE7_MODEL_METADATA["license"],
        dataset_source=PHASE7_MODEL_METADATA["dataset_source"],
        checkpoint_available=model_service.is_available,
        training_summary=PHASE7_MODEL_METADATA["training_summary"],
        test_metrics=PHASE7_MODEL_METADATA["test_metrics"],
        disclaimer=CLINICAL_DISCLAIMER,
    )


@router.get("/dashboard/summary", response_model=DashboardSummaryRead)
def dashboard_summary(
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> DashboardSummaryRead:
    """Return genuine database counts only — never fabricated statistics."""
    total_cases = db.query(Case).count()
    total_images = db.query(UploadedImage).count()
    total_assessments = db.query(Assessment).count()
    total_virtual_cases = db.query(VirtualDentalCase).count()
    total_reports = db.query(GeneratedReport).count()
    recent_cases = db.query(Case).order_by(Case.updated_at.desc()).limit(5).all()
    return DashboardSummaryRead(
        total_cases=total_cases,
        total_images=total_images,
        total_assessments=total_assessments,
        total_virtual_cases=total_virtual_cases,
        total_reports=total_reports,
        ai_model=get_model_status(db, settings),
        recent_cases=recent_cases,
        disclaimer=CLINICAL_DISCLAIMER,
    )
