"""Shared non-diagnostic wording, verified class mappings, and Phase 7 metrics."""
from __future__ import annotations

from typing import Any, Dict

# Exact Phase 8 required professional-review disclaimer
CLINICAL_DISCLAIMER = (
    "This application is an academic research prototype for dental image assessment. "
    "AI predictions identify image regions resembling annotated dental examples. "
    "They do not constitute a confirmed diagnosis, disease severity assessment or "
    "treatment recommendation. All findings require independent review by a qualified "
    "dental professional."
)

MODEL_UNAVAILABLE_MESSAGE = (
    "AI model not yet available. The trained YOLOv8s checkpoint "
    "(ai_model/models/baseline_yolov8s_best.pt) has not been transferred/verified "
    "locally or Ultralytics is not installed, so no automated predictions were generated. "
    "Your image has been stored safely for future assessment."
)

NO_DETECTIONS_MESSAGE = (
    "No AI-predicted regions passed the configured model threshold. "
    "This result does NOT indicate a healthy mouth and does not rule out dental caries. "
    "Independent review by a qualified dental professional is required."
)

# Verified clean Phase 7 training class mapping (checked directly against model.names)
EXPECTED_CLASS_MAPPING: Dict[int, str] = {
    0: "D",
    1: "d",
}

CLASS_DESCRIPTIONS: Dict[str, str] = {
    "D": "Permanent tooth with visible decay (possible affected-tooth region; requires professional review)",
    "d": "Primary tooth with visible decay (possible affected-tooth region; requires professional review)",
}

# Verified Phase 7 baseline test evaluation metrics (unmodified, user-reported)
PHASE7_MODEL_METADATA: Dict[str, Any] = {
    "model_name": "YOLOv8s",
    "model_version": "baseline_phase7",
    "architecture": "YOLOv8s (object detection)",
    "task_type": "object_detection",
    "framework": "Ultralytics 8.4.262",
    "license": "AGPL-3.0 (Ultralytics YOLOv8) or Enterprise",
    "dataset_source": "Zenodo 10.5281/zenodo.14827784 (CC BY 4.0)",
    "training_summary": {
        "epochs_completed": 69,
        "best_epoch": 49,
        "image_size": 640,
        "gpu": "Tesla T4",
        "random_seed": 42,
        "init_weights": "pretrained YOLOv8s",
        "checkpoint_drive_path": "MyDrive/AI-Dental-Assessment-System/Phase7/best.pt",
    },
    "test_metrics": {
        "overall": {
            "precision": 0.7790,
            "recall": 0.7681,
            "mAP50": 0.8066,
            "mAP50_95": 0.6416,
        },
        "class_D": {
            "label": "D",
            "description": "Permanent tooth with visible decay",
            "precision": 0.8424,
            "recall": 0.8695,
            "AP50": 0.9137,
            "AP50_95": 0.7223,
        },
        "class_d": {
            "label": "d",
            "description": "Primary tooth with visible decay",
            "precision": 0.7157,
            "recall": 0.6667,
            "AP50": 0.6994,
            "AP50_95": 0.5608,
        },
    },
}

CASE_STATUSES = ("draft", "assessed", "reviewed", "archived")
ASSESSMENT_STATUSES = ("model_unavailable", "pending", "completed", "failed")
VIRTUAL_CONDITION_CATEGORIES = (
    "healthy",
    "early_caries",
    "moderate_caries",
    "advanced_caries",
)
