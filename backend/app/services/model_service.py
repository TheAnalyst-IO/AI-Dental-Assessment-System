"""Thread-safe YOLOv8s model loading, inference, and annotation visualization service.

Loads the real trained checkpoint ONCE at application startup (never per request).
Never substitutes a generic pretrained model and never fabricates predictions when
the checkpoint is absent, corrupted, incompatible, or Ultralytics is not installed.
"""
from __future__ import annotations

import hashlib
import logging
import threading
import time
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from PIL import Image, ImageDraw, ImageFont

from app.core.config import Settings
from app.core.constants import (
    EXPECTED_CLASS_MAPPING,
    MODEL_UNAVAILABLE_MESSAGE,
    NO_DETECTIONS_MESSAGE,
    PHASE7_MODEL_METADATA,
)
from app.core.security import resolve_within_directory

logger = logging.getLogger(__name__)

# Consistent non-overlapping visual palette for D (permanent) and d (primary)
CLASS_COLORS_RGB: Dict[str, Tuple[int, int, int]] = {
    "D": (2, 132, 199),     # Sky blue (#0284C7) — permanent-tooth category
    "d": (217, 119, 6),     # Amber (#D97706) — primary-tooth category
}


def compute_sha256(path: Path, chunk_size: int = 1024 * 1024) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(chunk_size), b""):
            digest.update(chunk)
    return digest.hexdigest()


def detect_compute_environment(requested_device: str = "auto") -> Dict[str, Any]:
    """Detect CUDA GPU availability, CPU fallback, and available RAM safely."""
    cuda_available = False
    cuda_device_name: Optional[str] = None
    available_ram_mb: Optional[float] = None

    try:
        import torch
        cuda_available = bool(torch.cuda.is_available())
        if cuda_available:
            cuda_device_name = torch.cuda.get_device_name(0)
    except Exception:
        cuda_available = False

    try:
        import psutil
        available_ram_mb = round(psutil.virtual_memory().available / (1024 * 1024), 1)
    except Exception:
        available_ram_mb = None

    req = (requested_device or "auto").strip().lower()
    if req == "cuda" and cuda_available:
        selected = "cuda"
    elif req == "cpu":
        selected = "cpu"
    else:
        selected = "cuda" if cuda_available else "cpu"

    return {
        "selected_device": selected,
        "cuda_available": cuda_available,
        "cuda_device_name": cuda_device_name,
        "available_ram_mb": available_ram_mb,
    }


def validate_class_mapping(raw_names: Any) -> Tuple[bool, Dict[int, str], str]:
    """Verify loaded checkpoint names strictly match expected {0: 'D', 1: 'd'}."""
    if isinstance(raw_names, list):
        normalized = {i: str(v) for i, v in enumerate(raw_names)}
    elif isinstance(raw_names, dict):
        try:
            normalized = {int(k): str(v) for k, v in raw_names.items()}
        except (TypeError, ValueError):
            return False, {}, f"Invalid class map keys in checkpoint: {raw_names}"
    else:
        return False, {}, f"Checkpoint missing readable model.names metadata: {type(raw_names).__name__}"

    if normalized != EXPECTED_CLASS_MAPPING:
        return (
            False,
            normalized,
            f"Class mapping mismatch: checkpoint has {normalized}, expected {EXPECTED_CLASS_MAPPING}. "
            "Refusing to run inference to prevent mislabeled findings.",
        )
    return True, normalized, "Class mapping verified (0=D, 1=d)."


def render_annotated_image(
    source_image_path: Path,
    detections: List[Dict[str, Any]],
    predictions_dir: Path,
) -> Tuple[str, int, int]:
    """Save an annotated copy preserving original resolution; never alters the original."""
    predictions_dir.mkdir(parents=True, exist_ok=True)
    with Image.open(source_image_path) as im:
        rgb = im.convert("RGB")
        width_px, height_px = rgb.size
        draw = ImageDraw.Draw(rgb)

        try:
            font = ImageFont.load_default()
        except Exception:
            font = None

        stroke_w = max(2, min(6, int(round(min(width_px, height_px) / 220))))
        for det in detections:
            cls_name = str(det["class_name"])
            conf = float(det["confidence"])
            x1, y1, x2, y2 = [float(v) for v in det["bbox_xyxy"]]
            x1 = max(0, min(width_px - 1, int(round(x1))))
            y1 = max(0, min(height_px - 1, int(round(y1))))
            x2 = max(0, min(width_px - 1, int(round(x2))))
            y2 = max(0, min(height_px - 1, int(round(y2))))
            if x2 <= x1 or y2 <= y1:
                continue

            color = CLASS_COLORS_RGB.get(cls_name, (225, 29, 72))
            draw.rectangle([x1, y1, x2, y2], outline=color, width=stroke_w)

            label_text = f"{cls_name} {conf * 100:.1f}%"
            tag_h = 18
            tag_w = max(56, len(label_text) * 7 + 10)
            tag_y1 = max(0, y1 - tag_h)
            tag_y2 = tag_y1 + tag_h
            tag_x2 = min(width_px - 1, x1 + tag_w)
            draw.rectangle([x1, tag_y1, tag_x2, tag_y2], fill=color)
            draw.text((x1 + 5, tag_y1 + 3), label_text, fill=(255, 255, 255), font=font)

        # Compact non-occluding legend bar in bottom-left corner
        legend_text = "D: Permanent-tooth category  |  d: Primary-tooth category"
        lw = min(width_px - 8, len(legend_text) * 6 + 16)
        lh = 20
        ly1 = max(0, height_px - lh - 6)
        draw.rectangle([6, ly1, 6 + lw, ly1 + lh], fill=(15, 23, 42))
        draw.text((12, ly1 + 4), legend_text, fill=(241, 245, 249), font=font)

        filename = f"pred_{uuid.uuid4().hex}.jpg"
        out_path = resolve_within_directory(predictions_dir, filename)
        rgb.save(out_path, format="JPEG", quality=92)
        return filename, width_px, height_px


@dataclass
class InferenceResult:
    model_name: str
    model_version: str
    device: str
    image_width: int
    image_height: int
    confidence_threshold: float
    iou_threshold: float
    inference_time_ms: float
    total_detections: int
    count_D: int
    count_d: int
    predictions: List[Dict[str, Any]] = field(default_factory=list)
    annotated_filename: Optional[str] = None
    summary: str = ""


class DentalModelService:
    """Singleton YOLOv8s inference service loaded safely once per process."""

    def __init__(self) -> None:
        self._lock = threading.RLock()
        self._model: Any = None
        self._available: bool = False
        self._status: str = "model_unavailable"
        self._message: str = MODEL_UNAVAILABLE_MESSAGE
        self._device: str = "cpu"
        self._cuda_available: bool = False
        self._available_ram_mb: Optional[float] = None
        self._checkpoint_sha256: Optional[str] = None
        self._checkpoint_size_bytes: Optional[int] = None
        self._class_mapping: Dict[int, str] = {}
        self._load_time_ms: Optional[float] = None
        self._confidence_default: float = 0.25
        self._iou_default: float = 0.45
        self._imgsz: int = 640
        self._conf_upper_d: Optional[float] = None
        self._conf_lower_d: Optional[float] = None
        self._loaded_path: Optional[Path] = None

    @property
    def is_available(self) -> bool:
        return self._available

    def load_model(self, settings: Settings, force_reload: bool = False) -> bool:
        """Load and validate the YOLOv8s checkpoint once; fails gracefully."""
        with self._lock:
            if self._available and not force_reload and self._loaded_path == settings.dental_model_file_path:
                return True

            self._model = None
            self._available = False
            self._status = "model_unavailable"
            self._checkpoint_sha256 = None
            self._checkpoint_size_bytes = None
            self._class_mapping = {}
            self._load_time_ms = None
            self._confidence_default = settings.dental_model_confidence
            self._iou_default = settings.dental_model_iou
            self._imgsz = settings.dental_model_imgsz
            self._conf_upper_d = settings.dental_model_confidence_upper_d
            self._conf_lower_d = settings.dental_model_confidence_lower_d

            env_info = detect_compute_environment(settings.dental_model_device)
            self._device = env_info["selected_device"]
            self._cuda_available = env_info["cuda_available"]
            self._available_ram_mb = env_info["available_ram_mb"]

            model_path = settings.dental_model_file_path
            if not model_path.is_file():
                self._message = (
                    f"{MODEL_UNAVAILABLE_MESSAGE} (Expected checkpoint not found locally.)"
                )
                logger.info("Dental YOLOv8s checkpoint absent at %s; staying model_unavailable.", model_path)
                return False

            size_bytes = model_path.stat().st_size
            if size_bytes < 1024:
                self._message = (
                    "Model checkpoint file appears corrupted or truncated (< 1 KiB). "
                    "Inference disabled (model_unavailable)."
                )
                logger.warning("Corrupted checkpoint detected at %s (%d bytes).", model_path, size_bytes)
                return False

            try:
                sha256 = compute_sha256(model_path)
            except OSError as exc:
                self._message = f"Unable to read model checkpoint safely: {exc}"
                return False

            try:
                from ultralytics import YOLO
            except ImportError:
                self._checkpoint_sha256 = sha256
                self._checkpoint_size_bytes = size_bytes
                self._message = (
                    "Checkpoint file found, but the 'ultralytics' runtime package is not installed. "
                    "Install ultralytics to enable YOLOv8s inference."
                )
                logger.warning("ultralytics not installed; checkpoint found at %s.", model_path)
                return False

            t0 = time.perf_counter()
            try:
                loaded = YOLO(str(model_path))
                raw_names = getattr(loaded, "names", None) or getattr(getattr(loaded, "model", None), "names", None)
                ok, mapped, map_msg = validate_class_mapping(raw_names)
                if not ok:
                    self._message = map_msg
                    logger.error(map_msg)
                    return False

                # Move explicitly to configured device when possible
                if self._device == "cpu":
                    try:
                        import torch
                        torch.backends.mkldnn.enabled = False
                    except Exception:
                        pass
                if hasattr(loaded, "to"):
                    loaded.to(self._device)

                self._model = loaded
                self._available = True
                self._status = "ready"
                self._checkpoint_sha256 = sha256
                self._checkpoint_size_bytes = size_bytes
                self._class_mapping = mapped
                self._load_time_ms = round((time.perf_counter() - t0) * 1000.0, 2)
                self._loaded_path = model_path
                self._message = (
                    f"YOLOv8s checkpoint verified and loaded on {self._device} "
                    f"({self._load_time_ms:.1f} ms). Class mapping: 0=D, 1=d."
                )
                logger.info(self._message)
                return True
            except Exception as exc:
                self._model = None
                self._available = False
                self._status = "model_unavailable"
                self._message = f"Failed to load YOLOv8s checkpoint (corrupted or incompatible): {exc}"
                logger.exception("Error loading YOLOv8s checkpoint from %s", model_path)
                return False

    def get_status_dict(self) -> Dict[str, Any]:
        return {
            "available": self._available,
            "status": self._status,
            "active_model_name": PHASE7_MODEL_METADATA["model_name"] if self._available else None,
            "active_model_version": PHASE7_MODEL_METADATA["model_version"] if self._available else None,
            "task_type": PHASE7_MODEL_METADATA["task_type"] if self._available else None,
            "architecture": PHASE7_MODEL_METADATA["architecture"] if self._available else None,
            "dataset_source": PHASE7_MODEL_METADATA["dataset_source"],
            "checkpoint_sha256": self._checkpoint_sha256,
            "checkpoint_size_bytes": self._checkpoint_size_bytes,
            "class_mapping": {str(k): v for k, v in (self._class_mapping or EXPECTED_CLASS_MAPPING).items()},
            "device": self._device,
            "cuda_available": self._cuda_available,
            "available_ram_mb": self._available_ram_mb,
            "default_confidence_threshold": self._confidence_default,
            "iou_threshold": self._iou_default,
            "load_time_ms": self._load_time_ms,
            "evaluation_metrics": PHASE7_MODEL_METADATA["test_metrics"] if self._available else None,
            "message": self._message,
        }

    def predict_and_visualize(
        self,
        image_path: Path,
        predictions_dir: Path,
        confidence_threshold: Optional[float] = None,
    ) -> InferenceResult:
        """Run thread-safe inference on a validated image and generate an annotated copy."""
        if not self._available or self._model is None:
            raise RuntimeError("AI model is not available for inference.")

        # Apply approved server configuration; optional per-class overrides supported.
        base_conf = float(confidence_threshold if confidence_threshold is not None else self._confidence_default)
        min_fetch_conf = min(
            [base_conf]
            + ([self._conf_upper_d] if self._conf_upper_d is not None else [])
            + ([self._conf_lower_d] if self._conf_lower_d is not None else [])
        )

        with Image.open(image_path) as im:
            width_px, height_px = im.size

        with self._lock:
            import torch

            if self._device == "cpu":
                # Avoid oneDNN/MKLDNN "could not create a primitive" errors inside
                # FastAPI worker threads on memory-constrained Windows CPU hosts.
                try:
                    torch.backends.mkldnn.enabled = False
                except Exception:
                    pass

            t0 = time.perf_counter()
            with torch.inference_mode():
                results = self._model.predict(
                    source=str(image_path),
                    imgsz=self._imgsz,
                    conf=min_fetch_conf,
                    iou=self._iou_default,
                    device=self._device,
                    verbose=False,
                )
            elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 2)

        detections: List[Dict[str, Any]] = []
        if results and len(results) > 0:
            boxes = getattr(results[0], "boxes", None)
            if boxes is not None and len(boxes) > 0:
                xyxy_list = boxes.xyxy.tolist()
                cls_list = boxes.cls.tolist()
                conf_list = boxes.conf.tolist()
                for xyxy, cls_raw, conf_raw in zip(xyxy_list, cls_list, conf_list):
                    cls_id = int(round(cls_raw))
                    if cls_id not in EXPECTED_CLASS_MAPPING:
                        continue
                    cls_name = EXPECTED_CLASS_MAPPING[cls_id]
                    conf = float(conf_raw)
                    # Enforce class-specific threshold if configured
                    required_conf = (
                        self._conf_upper_d
                        if (cls_name == "D" and self._conf_upper_d is not None)
                        else self._conf_lower_d
                        if (cls_name == "d" and self._conf_lower_d is not None)
                        else base_conf
                    )
                    if conf < required_conf:
                        continue
                    x1, y1, x2, y2 = (float(v) for v in xyxy[:4])
                    x1 = max(0.0, min(float(width_px), x1))
                    y1 = max(0.0, min(float(height_px), y1))
                    x2 = max(0.0, min(float(width_px), x2))
                    y2 = max(0.0, min(float(height_px), y2))
                    if x2 <= x1 or y2 <= y1:
                        continue
                    detections.append(
                        {
                            "class_id": cls_id,
                            "class_name": cls_name,
                            "confidence": round(conf, 4),
                            "bbox_xyxy": [round(x1, 1), round(y1, 1), round(x2, 1), round(y2, 1)],
                        }
                    )

        detections.sort(key=lambda d: d["confidence"], reverse=True)
        count_upper_d = sum(1 for d in detections if d["class_name"] == "D")
        count_lower_d = sum(1 for d in detections if d["class_name"] == "d")

        annotated_filename, w_px, h_px = render_annotated_image(
            source_image_path=image_path,
            detections=detections,
            predictions_dir=predictions_dir,
        )

        if not detections:
            summary = NO_DETECTIONS_MESSAGE
        else:
            summary = (
                f"Detected {len(detections)} AI-predicted region(s) for professional review "
                f"(D: {count_upper_d}, d: {count_lower_d}) at threshold {base_conf:.2f}. "
                "Predictions mark possible affected-tooth regions, not confirmed diagnoses."
            )

        return InferenceResult(
            model_name=PHASE7_MODEL_METADATA["model_name"],
            model_version=PHASE7_MODEL_METADATA["model_version"],
            device=self._device,
            image_width=w_px,
            image_height=h_px,
            confidence_threshold=base_conf,
            iou_threshold=self._iou_default,
            inference_time_ms=elapsed_ms,
            total_detections=len(detections),
            count_D=count_upper_d,
            count_d=count_lower_d,
            predictions=detections,
            annotated_filename=annotated_filename,
            summary=summary,
        )


# Process-wide singleton instance loaded once during FastAPI lifespan startup.
model_service = DentalModelService()
