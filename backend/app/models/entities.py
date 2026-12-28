"""Relational ORM entities compatible with SQLite and PostgreSQL."""
from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Optional

from sqlalchemy import (
    JSON,
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.constants import CLINICAL_DISCLAIMER
from app.database.base import Base, utc_now


class VirtualDentalCase(Base):
    """Simulated educational case for the 2D virtual dental simulator."""

    __tablename__ = "virtual_dental_cases"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    code: Mapped[str] = mapped_column(String(40), unique=True, nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(160), nullable=False)
    condition_category: Mapped[str] = mapped_column(String(40), nullable=False, index=True)
    tooth_code: Mapped[str] = mapped_column(String(10), nullable=False)
    affected_surface: Mapped[str] = mapped_column(String(80), nullable=False)
    severity_label: Mapped[str] = mapped_column(String(80), nullable=False)
    educational_summary: Mapped[str] = mapped_column(Text, nullable=False)
    is_simulated: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    tooth_highlights: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON, nullable=True)
    reference_source: Mapped[str] = mapped_column(String(240), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)

    cases: Mapped[List["Case"]] = relationship("Case", back_populates="virtual_case")


class Case(Base):
    """Academic case record using a fictional non-PII reference ID."""

    __tablename__ = "cases"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    case_reference: Mapped[str] = mapped_column(String(32), unique=True, nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(160), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(24), nullable=False, default="draft", index=True)
    virtual_case_id: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("virtual_dental_cases.id", ondelete="SET NULL"), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False
    )

    virtual_case: Mapped[Optional["VirtualDentalCase"]] = relationship(
        "VirtualDentalCase", back_populates="cases"
    )
    images: Mapped[List["UploadedImage"]] = relationship(
        "UploadedImage", back_populates="case", cascade="all, delete-orphan"
    )
    assessments: Mapped[List["Assessment"]] = relationship(
        "Assessment", back_populates="case", cascade="all, delete-orphan"
    )
    notes: Mapped[List["CaseNote"]] = relationship(
        "CaseNote", back_populates="case", cascade="all, delete-orphan"
    )
    reports: Mapped[List["GeneratedReport"]] = relationship(
        "GeneratedReport", back_populates="case", cascade="all, delete-orphan"
    )


class UploadedImage(Base):
    """Metadata for a validated intraoral image stored outside the frontend."""

    __tablename__ = "uploaded_images"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    case_id: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("cases.id", ondelete="CASCADE"), nullable=True, index=True
    )
    stored_filename: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    original_filename: Mapped[str] = mapped_column(String(160), nullable=False)
    content_type: Mapped[str] = mapped_column(String(64), nullable=False)
    file_size_bytes: Mapped[int] = mapped_column(Integer, nullable=False)
    width_px: Mapped[int] = mapped_column(Integer, nullable=False)
    height_px: Mapped[int] = mapped_column(Integer, nullable=False)
    sha256_checksum: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    relative_storage_path: Mapped[str] = mapped_column(String(255), nullable=False)
    uploaded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)

    case: Mapped[Optional["Case"]] = relationship("Case", back_populates="images")
    assessments: Mapped[List["Assessment"]] = relationship(
        "Assessment", back_populates="image", cascade="all, delete-orphan"
    )


class ModelVersion(Base):
    """Registry of genuinely trained and evaluated AI model versions."""

    __tablename__ = "model_versions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    version: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True)
    task_type: Mapped[str] = mapped_column(String(40), nullable=False)
    architecture: Mapped[str] = mapped_column(String(120), nullable=False)
    dataset_source: Mapped[str] = mapped_column(String(240), nullable=False)
    weights_path: Mapped[str] = mapped_column(String(255), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    evaluation_metrics: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)

    assessments: Mapped[List["Assessment"]] = relationship("Assessment", back_populates="model_version")


class Assessment(Base):
    """Result record for an image assessment run."""

    __tablename__ = "assessments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    case_id: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("cases.id", ondelete="CASCADE"), nullable=True, index=True
    )
    image_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("uploaded_images.id", ondelete="CASCADE"), nullable=False, index=True
    )
    model_version_id: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("model_versions.id", ondelete="SET NULL"), nullable=True
    )
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="model_unavailable", index=True)
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    confidence_threshold: Mapped[float] = mapped_column(Float, nullable=False, default=0.25)
    predictions: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON, nullable=True)
    annotated_image_path: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    disclaimer: Mapped[str] = mapped_column(Text, nullable=False, default=CLINICAL_DISCLAIMER)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)

    case: Mapped[Optional["Case"]] = relationship("Case", back_populates="assessments")
    image: Mapped["UploadedImage"] = relationship("UploadedImage", back_populates="assessments")
    model_version: Mapped[Optional["ModelVersion"]] = relationship("ModelVersion", back_populates="assessments")
    reports: Mapped[List["GeneratedReport"]] = relationship("GeneratedReport", back_populates="assessment")


class TreatmentInformation(Base):
    """Credible educational treatment-planning pathways (non-prescriptive)."""

    __tablename__ = "treatment_information"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    condition_key: Mapped[str] = mapped_column(String(60), unique=True, nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(160), nullable=False)
    overview: Mapped[str] = mapped_column(Text, nullable=False)
    general_care_options: Mapped[List[str]] = mapped_column(JSON, nullable=False)
    professional_pathway: Mapped[List[str]] = mapped_column(JSON, nullable=False)
    prevention_tips: Mapped[List[str]] = mapped_column(JSON, nullable=False)
    source_name: Mapped[str] = mapped_column(String(180), nullable=False)
    source_url: Mapped[str] = mapped_column(String(400), nullable=False)
    safety_disclaimer: Mapped[str] = mapped_column(Text, nullable=False, default=CLINICAL_DISCLAIMER)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False
    )


class CaseNote(Base):
    """Educational/review notes attached to a case (non-PII)."""

    __tablename__ = "case_notes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    case_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("cases.id", ondelete="CASCADE"), nullable=False, index=True
    )
    author_label: Mapped[str] = mapped_column(String(80), nullable=False, default="Reviewer")
    note_text: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False
    )

    case: Mapped["Case"] = relationship("Case", back_populates="notes")


class GeneratedReport(Base):
    """Metadata record for downloadable PDF case reports."""

    __tablename__ = "generated_reports"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    case_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("cases.id", ondelete="CASCADE"), nullable=False, index=True
    )
    assessment_id: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("assessments.id", ondelete="SET NULL"), nullable=True
    )
    report_filename: Mapped[str] = mapped_column(String(160), unique=True, nullable=False)
    relative_storage_path: Mapped[str] = mapped_column(String(255), nullable=False)
    file_size_bytes: Mapped[int] = mapped_column(Integer, nullable=False)
    includes_ai_predictions: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    generated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)

    case: Mapped["Case"] = relationship("Case", back_populates="reports")
    assessment: Mapped[Optional["Assessment"]] = relationship("Assessment", back_populates="reports")
