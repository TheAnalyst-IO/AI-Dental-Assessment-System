"""Application configuration loaded from environment variables."""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import List, Optional, Set

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parents[2]
PROJECT_ROOT = BACKEND_DIR.parent


class Settings(BaseSettings):
    """Typed application settings with safe local-development defaults."""

    model_config = SettingsConfigDict(
        env_file=(str(PROJECT_ROOT / ".env"), str(BACKEND_DIR / ".env")),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "AI-Assisted Dental Image Assessment and Virtual Treatment Planning System"
    app_env: str = "development"
    app_version: str = "0.2.0"
    debug: bool = True

    backend_host: str = "127.0.0.1"
    backend_port: int = 8000
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    database_url: str = f"sqlite:///{(BACKEND_DIR / 'dental_assessment.db').as_posix()}"

    upload_dir: str = str(PROJECT_ROOT / "storage" / "uploads")
    predictions_dir: str = str(PROJECT_ROOT / "storage" / "predictions")
    reports_dir: str = str(PROJECT_ROOT / "storage" / "reports")
    max_upload_size_mb: int = 10
    allowed_image_extensions: str = ".jpg,.jpeg,.png,.webp"
    allowed_image_mime_types: str = "image/jpeg,image/png,image/webp"

    # Legacy flags retained for backward compatibility with existing tests/env files
    ai_model_enabled: bool = False
    ai_model_path: str = str(PROJECT_ROOT / "ai_model" / "models")
    ai_model_version: str = "baseline_phase7"
    ai_confidence_threshold: float = 0.25
    ai_device: str = "auto"

    # Phase 8 YOLOv8s configuration environment variables
    dental_model_path: str = Field(
        default=str(PROJECT_ROOT / "ai_model" / "models" / "baseline_yolov8s_best.pt"),
        alias="DENTAL_MODEL_PATH",
    )
    dental_model_device: str = Field(default="auto", alias="DENTAL_MODEL_DEVICE")
    dental_model_confidence: float = Field(default=0.25, ge=0.05, le=0.95, alias="DENTAL_MODEL_CONFIDENCE")
    dental_model_iou: float = Field(default=0.45, ge=0.1, le=0.95, alias="DENTAL_MODEL_IOU")
    dental_model_imgsz: int = Field(default=640, ge=320, le=1280, alias="DENTAL_MODEL_IMGSZ")
    dental_model_confidence_upper_d: Optional[float] = Field(
        default=None, ge=0.05, le=0.95, alias="DENTAL_MODEL_CONFIDENCE_D"
    )
    dental_model_confidence_lower_d: Optional[float] = Field(
        default=None, ge=0.05, le=0.95, alias="DENTAL_MODEL_CONFIDENCE_d"
    )

    @property
    def cors_origins_list(self) -> List[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def allowed_extensions_set(self) -> Set[str]:
        return {
            ext.strip().lower() if ext.strip().startswith(".") else f".{ext.strip().lower()}"
            for ext in self.allowed_image_extensions.split(",")
            if ext.strip()
        }

    @property
    def allowed_mime_types_set(self) -> Set[str]:
        return {m.strip().lower() for m in self.allowed_image_mime_types.split(",") if m.strip()}

    @property
    def max_upload_size_bytes(self) -> int:
        return self.max_upload_size_mb * 1024 * 1024

    @property
    def upload_dir_path(self) -> Path:
        path = Path(self.upload_dir)
        if not path.is_absolute():
            path = (BACKEND_DIR / path).resolve()
        return path.resolve()

    @property
    def predictions_dir_path(self) -> Path:
        path = Path(self.predictions_dir)
        if not path.is_absolute():
            path = (BACKEND_DIR / path).resolve()
        return path.resolve()

    @property
    def reports_dir_path(self) -> Path:
        path = Path(self.reports_dir)
        if not path.is_absolute():
            path = (BACKEND_DIR / path).resolve()
        return path.resolve()

    @property
    def ai_model_dir_path(self) -> Path:
        path = Path(self.ai_model_path)
        if not path.is_absolute():
            path = (BACKEND_DIR / path).resolve()
        return path.resolve()

    @property
    def dental_model_file_path(self) -> Path:
        path = Path(self.dental_model_path)
        if not path.is_absolute():
            path = (BACKEND_DIR / path).resolve()
        return path.resolve()


@lru_cache()
def get_settings() -> Settings:
    """Return cached Settings instance."""
    return Settings()
