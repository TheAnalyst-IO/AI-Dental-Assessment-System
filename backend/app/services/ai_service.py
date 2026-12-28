"""AI model availability & assessment orchestration service.

Integrates the thread-safe YOLOv8s singleton (model_service.py) while strictly
preserving honest model_unavailable behavior whenever the real checkpoint is
missing, corrupted, or Ultralytics is not installed.
"""
from __future__ import annotations

import logging
from typing import Optional

from sqlalchemy.orm import Session

from app.core.config import Settings
from app.core.constants import CLINICAL_DISCLAIMER, PHASE7_MODEL_METADATA
from app.models import Assessment, ModelVersion, UploadedImage
from app.schemas import ModelStatusRead
from app.services.image_service import get_image_file_path
from app.services.model_service import model_service

logger = logging.getLogger(__name__)


def get_model_status(db: Session, settings: Settings) -> ModelStatusRead:
    """Report actual model availability from the loaded singleton service."""
    _ = db  # reserved for future multi-version DB lookups
    status_dict = model_service.get_status_dict()
    if not status_dict["available"]:
        status_dict["default_confidence_threshold"] = settings.dental_model_confidence
        status_dict["iou_threshold"] = settings.dental_model_iou
    return ModelStatusRead(**status_dict)


def _get_or_create_active_model_version(db: Session, settings: Settings) -> Optional[ModelVersion]:
    status_dict = model_service.get_status_dict()
    if not status_dict["available"]:
        return None
    version_tag = PHASE7_MODEL_METADATA["model_version"]
    existing = db.query(ModelVersion).filter(ModelVersion.version == version_tag).first()
    if existing is not None:
        return existing
    record = ModelVersion(
        name=PHASE7_MODEL_METADATA["model_name"],
        version=version_tag,
        task_type=PHASE7_MODEL_METADATA["task_type"],
        architecture=PHASE7_MODEL_METADATA["architecture"],
        dataset_source=PHASE7_MODEL_METADATA["dataset_source"],
        weights_path=settings.dental_model_file_path.name,
        is_active=True,
        evaluation_metrics=PHASE7_MODEL_METADATA["test_metrics"],
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


def create_assessment_record(
    db: Session,
    settings: Settings,
    image: UploadedImage,
    case_id: Optional[int],
    confidence_threshold: Optional[float] = None,
) -> Assessment:
    """Run real YOLOv8s inference when available; otherwise record honest model_unavailable."""
    effective_conf = (
        float(confidence_threshold)
        if confidence_threshold is not None
        else float(settings.dental_model_confidence)
    )
    target_case_id = case_id if case_id is not None else image.case_id

    if not model_service.is_available:
        assessment = Assessment(
            case_id=target_case_id,
            image_id=image.id,
            model_version_id=None,
            status="model_unavailable",
            summary=model_service.get_status_dict()["message"],
            confidence_threshold=effective_conf,
            predictions=None,
            annotated_image_path=None,
            disclaimer=CLINICAL_DISCLAIMER,
        )
        db.add(assessment)
        db.commit()
        db.refresh(assessment)
        return assessment

    image_path = get_image_file_path(image, settings)
    try:
        result = model_service.predict_and_visualize(
            image_path=image_path,
            predictions_dir=settings.predictions_dir_path,
            confidence_threshold=effective_conf,
        )
    except Exception as exc:
        logger.exception("Inference failed for image_id=%s", image.id)
        assessment = Assessment(
            case_id=target_case_id,
            image_id=image.id,
            model_version_id=None,
            status="failed",
            summary=f"Inference failed safely: {exc}",
            confidence_threshold=effective_conf,
            predictions=None,
            annotated_image_path=None,
            disclaimer=CLINICAL_DISCLAIMER,
        )
        db.add(assessment)
        db.commit()
        db.refresh(assessment)
        return assessment

    mv = _get_or_create_active_model_version(db, settings)
    structured_payload = {
        "model_available": True,
        "model_name": result.model_name,
        "model_version": result.model_version,
        "device": result.device,
        "image_width": result.image_width,
        "image_height": result.image_height,
        "confidence_threshold": result.confidence_threshold,
        "iou_threshold": result.iou_threshold,
        "inference_time_ms": result.inference_time_ms,
        "total_detections": result.total_detections,
        "count_D": result.count_D,
        "count_d": result.count_d,
        "detections": result.predictions,
        "disclaimer_required": True,
    }

    assessment = Assessment(
        case_id=target_case_id,
        image_id=image.id,
        model_version_id=mv.id if mv is not None else None,
        status="completed",
        summary=result.summary,
        confidence_threshold=result.confidence_threshold,
        predictions=structured_payload,
        annotated_image_path=result.annotated_filename,
        disclaimer=CLINICAL_DISCLAIMER,
    )
    db.add(assessment)
    db.commit()
    db.refresh(assessment)
    return assessment
