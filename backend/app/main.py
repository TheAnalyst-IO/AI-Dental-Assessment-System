"""FastAPI application entrypoint."""
from __future__ import annotations

from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import api_router
from app.core.config import get_settings
from app.core.constants import CLINICAL_DISCLAIMER
from app.database.base import Base
from app.database.seed import seed_educational_data
from app.database.session import SessionLocal, engine
from app.services.model_service import model_service
from app import models  # noqa: F401 - ensures ORM metadata is registered


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncGenerator[None, None]:
    if not getattr(_app.state, "skip_default_init", False):
        settings = get_settings()
        settings.upload_dir_path.mkdir(parents=True, exist_ok=True)
        settings.predictions_dir_path.mkdir(parents=True, exist_ok=True)
        settings.reports_dir_path.mkdir(parents=True, exist_ok=True)

        # Create tables if absent (Alembic manages versioned migrations in production).
        Base.metadata.create_all(bind=engine)
        db = SessionLocal()
        try:
            seed_educational_data(db)
        finally:
            db.close()

        # Load YOLOv8s checkpoint ONCE at startup (safe fallback to model_unavailable).
        model_service.load_model(settings)
    yield


def create_app() -> FastAPI:
    settings = get_settings()
    application = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description=(
            f"{CLINICAL_DISCLAIMER}\n\n"
            "REST API powering AI-assisted dental image assessment with trained YOLOv8s baseline_phase7 model, "
            "2D virtual dental simulation, educational treatment-planning support, and case management."
        ),
        lifespan=lifespan,
    )

    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    application.include_router(api_router, prefix="/api/v1")

    @application.get("/", tags=["Root"])
    def root() -> dict:
        return {
            "application": settings.app_name,
            "version": settings.app_version,
            "docs_url": "/docs",
            "api_prefix": "/api/v1",
            "disclaimer": CLINICAL_DISCLAIMER,
        }

    return application


app = create_app()
