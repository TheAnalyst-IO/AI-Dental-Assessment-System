"""Versioned FastAPI router registration (/api/v1)."""
from __future__ import annotations

from fastapi import APIRouter

from app.api import assessments, cases, education, images, reports, system

api_router = APIRouter()
api_router.include_router(system.router, tags=["System & Dashboard"])
api_router.include_router(cases.router, prefix="/cases", tags=["Cases & Notes"])
api_router.include_router(images.router, prefix="/images", tags=["Image Uploads"])
api_router.include_router(assessments.router, prefix="/assessments", tags=["Assessments"])
api_router.include_router(reports.router, prefix="/reports", tags=["Reports"])
api_router.include_router(education.router, tags=["Virtual Simulation & Education"])
