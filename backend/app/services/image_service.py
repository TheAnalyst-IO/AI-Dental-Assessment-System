"""Safe intraoral image upload validation and private file storage."""
from __future__ import annotations

import hashlib
import io
import uuid
from pathlib import Path
from typing import Optional, Tuple

from fastapi import HTTPException, UploadFile, status
from PIL import Image, UnidentifiedImageError
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.core.security import resolve_within_directory, sanitize_display_filename
from app.models import Case, UploadedImage

_FORMAT_TO_EXT_MIME: dict[str, Tuple[str, str]] = {
    "JPEG": (".jpg", "image/jpeg"),
    "PNG": (".png", "image/png"),
    "WEBP": (".webp", "image/webp"),
}


async def save_validated_image(
    upload: UploadFile,
    db: Session,
    settings: Settings,
    case_id: Optional[int] = None,
) -> UploadedImage:
    """Validate an uploaded image strictly and store it outside the public web root."""
    if case_id is not None:
        case = db.query(Case).filter(Case.id == case_id).first()
        if case is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Case with id={case_id} was not found.",
            )

    display_name = sanitize_display_filename(upload.filename or "upload.jpg")
    ext = Path(display_name).suffix.lower()
    if ext not in settings.allowed_extensions_set:
        allowed = ", ".join(sorted(settings.allowed_extensions_set))
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported file extension '{ext or '(none)'}'. Allowed extensions: {allowed}.",
        )

    declared_mime = (upload.content_type or "").split(";")[0].strip().lower()
    if declared_mime not in settings.allowed_mime_types_set:
        allowed_mimes = ", ".join(sorted(settings.allowed_mime_types_set))
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported content type '{declared_mime or '(none)'}'. Allowed types: {allowed_mimes}.",
        )

    # Read at most limit + 1 byte to reject oversized uploads safely in memory.
    raw_bytes = await upload.read(settings.max_upload_size_bytes + 1)
    if not raw_bytes:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file is empty.",
        )
    if len(raw_bytes) > settings.max_upload_size_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_CONTENT_TOO_LARGE,
            detail=f"File exceeds maximum allowed size of {settings.max_upload_size_mb} MB.",
        )

    # Verify image content integrity with Pillow to block disguised payloads.
    try:
        with Image.open(io.BytesIO(raw_bytes)) as img:
            img.verify()
        with Image.open(io.BytesIO(raw_bytes)) as img:
            detected_format = (img.format or "").upper()
            width_px, height_px = img.size
    except (UnidentifiedImageError, OSError, SyntaxError, ValueError) as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file is corrupted or is not a valid image.",
        ) from exc

    if detected_format not in _FORMAT_TO_EXT_MIME:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Detected image format '{detected_format or 'unknown'}' is not permitted.",
        )

    canonical_ext, canonical_mime = _FORMAT_TO_EXT_MIME[detected_format]
    sha256_checksum = hashlib.sha256(raw_bytes).hexdigest()
    stored_filename = f"{uuid.uuid4().hex}{canonical_ext}"

    upload_root = settings.upload_dir_path
    upload_root.mkdir(parents=True, exist_ok=True)
    target_path = resolve_within_directory(upload_root, stored_filename)
    target_path.write_bytes(raw_bytes)

    record = UploadedImage(
        case_id=case_id,
        stored_filename=stored_filename,
        original_filename=display_name,
        content_type=canonical_mime,
        file_size_bytes=len(raw_bytes),
        width_px=width_px,
        height_px=height_px,
        sha256_checksum=sha256_checksum,
        relative_storage_path=stored_filename,
    )
    try:
        db.add(record)
        db.commit()
        db.refresh(record)
    except Exception:
        db.rollback()
        if target_path.exists():
            target_path.unlink()
        raise

    return record


def get_image_file_path(image: UploadedImage, settings: Settings) -> Path:
    """Resolve stored image path safely within UPLOAD_DIR."""
    try:
        resolved = resolve_within_directory(settings.upload_dir_path, image.relative_storage_path)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid stored image reference.",
        ) from exc
    if not resolved.is_file():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Stored image file could not be found on disk.",
        )
    return resolved
