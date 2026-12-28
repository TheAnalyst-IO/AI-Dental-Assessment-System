"""Validated image upload and safe streaming endpoints."""
from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.database.session import get_db
from app.models import UploadedImage
from app.schemas import UploadedImageRead
from app.services.image_service import get_image_file_path, save_validated_image

router = APIRouter()


@router.post("/upload", response_model=UploadedImageRead, status_code=status.HTTP_201_CREATED)
async def upload_image(
    file: UploadFile = File(...),
    case_id: Optional[int] = Form(default=None),
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> UploadedImage:
    return await save_validated_image(upload=file, db=db, settings=settings, case_id=case_id)


@router.get("/{image_id}", response_model=UploadedImageRead)
def get_image_metadata(image_id: int, db: Session = Depends(get_db)) -> UploadedImage:
    image = db.query(UploadedImage).filter(UploadedImage.id == image_id).first()
    if image is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Image not found.")
    return image


@router.get("/{image_id}/content")
def get_image_content(
    image_id: int,
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> FileResponse:
    image = db.query(UploadedImage).filter(UploadedImage.id == image_id).first()
    if image is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Image not found.")
    file_path = get_image_file_path(image, settings)
    return FileResponse(path=str(file_path), media_type=image.content_type)
