"""Request and response schemas for the Dental Assessment REST API."""
from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict, Field, model_validator


class HealthRead(BaseModel):
    status: str
    app_name: str
    version: str
    environment: str
    database_connected: bool
    ai_model_available: bool
    disclaimer: str


class ModelStatusRead(BaseModel):
    available: bool
    status: str
    active_model_name: Optional[str] = None
    active_model_version: Optional[str] = None
    task_type: Optional[str] = None
    architecture: Optional[str] = None
    dataset_source: Optional[str] = None
    checkpoint_sha256: Optional[str] = None
    checkpoint_size_bytes: Optional[int] = None
    class_mapping: Optional[Dict[str, str]] = None
    device: str = "cpu"
    cuda_available: bool = False
    available_ram_mb: Optional[float] = None
    default_confidence_threshold: float = 0.25
    iou_threshold: float = 0.45
    load_time_ms: Optional[float] = None
    evaluation_metrics: Optional[Dict[str, Any]] = None
    message: str


class ModelMetricsRead(BaseModel):
    model_name: str
    model_version: str
    architecture: str
    framework: str
    license: str
    dataset_source: str
    checkpoint_available: bool
    training_summary: Dict[str, Any]
    test_metrics: Dict[str, Any]
    disclaimer: str


class VirtualDentalCaseRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    code: str
    title: str
    condition_category: str
    tooth_code: str
    affected_surface: str
    severity_label: str
    educational_summary: str
    is_simulated: bool
    tooth_highlights: Optional[Dict[str, Any]] = None
    reference_source: str
    created_at: datetime


class TreatmentInformationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    condition_key: str
    title: str
    overview: str
    general_care_options: List[str]
    professional_pathway: List[str]
    prevention_tips: List[str]
    source_name: str
    source_url: str
    safety_disclaimer: str
    updated_at: datetime


class UploadedImageRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    case_id: Optional[int] = None
    stored_filename: str
    original_filename: str
    content_type: str
    file_size_bytes: int
    width_px: int
    height_px: int
    sha256_checksum: str
    uploaded_at: datetime


class AssessmentCreate(BaseModel):
    image_id: int
    case_id: Optional[int] = None
    # Optional backward-compatible override; server config threshold is used when omitted.
    confidence_threshold: Optional[float] = Field(default=None, ge=0.05, le=0.95)


class AssessmentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    case_id: Optional[int] = None
    image_id: int
    model_version_id: Optional[int] = None
    status: str
    summary: str
    confidence_threshold: float
    predictions: Optional[Dict[str, Any]] = None
    annotated_image_path: Optional[str] = None
    disclaimer: str
    created_at: datetime

    # Derived Phase 8 structured fields populated consistently across all endpoints
    model_available: bool = False
    has_visualization: bool = False

    @model_validator(mode="after")
    def _populate_derived_flags(self) -> "AssessmentRead":
        self.model_available = self.status == "completed" and self.predictions is not None
        self.has_visualization = bool(self.annotated_image_path)
        return self


class CaseNoteCreate(BaseModel):
    author_label: str = Field(default="Reviewer", min_length=1, max_length=80)
    note_text: str = Field(..., min_length=1, max_length=2000)


class CaseNoteRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    case_id: int
    author_label: str
    note_text: str
    created_at: datetime
    updated_at: datetime


class CaseCreate(BaseModel):
    title: str = Field(..., min_length=2, max_length=160)
    description: Optional[str] = Field(default=None, max_length=2000)
    virtual_case_id: Optional[int] = None
    case_reference: Optional[str] = Field(default=None, max_length=32)


class CaseUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=2, max_length=160)
    description: Optional[str] = Field(default=None, max_length=2000)
    status: Optional[str] = Field(default=None, max_length=24)
    virtual_case_id: Optional[int] = None


class CaseRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    case_reference: str
    title: str
    description: Optional[str] = None
    status: str
    virtual_case_id: Optional[int] = None
    created_at: datetime
    updated_at: datetime


class CaseDetailRead(CaseRead):
    virtual_case: Optional[VirtualDentalCaseRead] = None
    images: List[UploadedImageRead] = Field(default_factory=list)
    assessments: List[AssessmentRead] = Field(default_factory=list)
    notes: List[CaseNoteRead] = Field(default_factory=list)


class DashboardSummaryRead(BaseModel):
    total_cases: int
    total_images: int
    total_assessments: int
    total_virtual_cases: int
    total_reports: int = 0
    ai_model: ModelStatusRead
    recent_cases: List[CaseRead]
    disclaimer: str


class ReportCreate(BaseModel):
    case_id: int
    assessment_id: Optional[int] = None
    include_original_image: bool = True
    condition_key: Optional[str] = Field(default=None, max_length=60)


class ReportRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    case_id: int
    assessment_id: Optional[int] = None
    report_filename: str
    file_size_bytes: int
    includes_ai_predictions: bool
    generated_at: datetime
