"""Path containment and filename sanitization helpers."""
from __future__ import annotations

import os
import re
from pathlib import Path

_SAFE_FILENAME_RE = re.compile(r"[^A-Za-z0-9._-]+")


def sanitize_display_filename(filename: str, max_length: int = 120) -> str:
    """Strip directory components and unsafe characters for display metadata only."""
    basename = os.path.basename(filename or "upload.jpg").strip()
    cleaned = _SAFE_FILENAME_RE.sub("_", basename).lstrip(".")
    if not cleaned:
        cleaned = "upload.jpg"
    if len(cleaned) > max_length:
        stem, ext = os.path.splitext(cleaned)
        cleaned = stem[: max(1, max_length - len(ext))] + ext
    return cleaned


def resolve_within_directory(base_dir: Path, relative_path: str) -> Path:
    """Resolve relative_path inside base_dir, raising ValueError on traversal."""
    if not relative_path or os.path.isabs(relative_path):
        raise ValueError("Invalid storage path.")
    base_resolved = base_dir.resolve()
    candidate = (base_resolved / relative_path).resolve()
    try:
        candidate.relative_to(base_resolved)
    except ValueError as exc:
        raise ValueError("Path escapes allowed storage directory.") from exc
    return candidate
