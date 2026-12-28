"""Phase 8 backend integration tests for YOLOv8s model service, API, visualization, and PDF.

NOTE: These are UNIT / MOCKED-RUNTIME tests so they verify the full integration pipeline
without fabricating a real trained checkpoint. Real checkpoint inference is executed only
after MyDrive/AI-Dental-Assessment-System/Phase7/best.pt is transferred locally and
verified with ai_model/models/verify_checkpoint.py.
"""
from __future__ import annotations

import io
from pathlib import Path
from typing import Any

import numpy as np
from fastapi.testclient import TestClient
from PIL import Image
from pypdf import PdfReader

from app.core.config import Settings
from app.services.model_service import (
    DentalModelService,
    model_service,
    render_annotated_image,
    validate_class_mapping,
)
from tests.conftest import make_image_bytes


class _FakeTensorList:
    def __init__(self, data: list) -> None:
        self._data = data

    def tolist(self) -> list:
        return self._data


class _FakeBoxes:
    def __init__(self, xyxy: list, cls: list, conf: list) -> None:
        self.xyxy = _FakeTensorList(xyxy)
        self.cls = _FakeTensorList(cls)
        self.conf = _FakeTensorList(conf)

    def __len__(self) -> int:
        return len(self.conf._data)


class _FakeResult:
    def __init__(self, boxes: _FakeBoxes) -> None:
        self.boxes = boxes


class _FakeYOLO:
    """Minimal fake Ultralytics YOLO wrapper strictly for unit testing."""

    def __init__(self, names: Any, detections: tuple[list, list, list]) -> None:
        self.names = names
        self._detections = detections

    def to(self, _device: str) -> None:
        return None

    def predict(self, **_kwargs: Any) -> list:
        return [_FakeResult(_FakeBoxes(*self._detections))]


def test_class_mapping_validation() -> None:
    ok, mapped, _msg = validate_class_mapping({0: "D", 1: "d"})
    assert ok is True
    assert mapped == {0: "D", 1: "d"}

    ok_list, mapped_list, _ = validate_class_mapping(["D", "d"])
    assert ok_list is True
    assert mapped_list == {0: "D", 1: "d"}

    bad_order, _m, msg = validate_class_mapping({0: "d", 1: "D"})
    assert bad_order is False
    assert "mismatch" in msg.lower()

    bad_names, _m2, _ = validate_class_mapping({0: "cat", 1: "dog"})
    assert bad_names is False


def test_missing_and_corrupted_checkpoint_stay_unavailable(tmp_path: Path) -> None:
    svc = DentalModelService()
    missing_settings = Settings(
        DENTAL_MODEL_PATH=str(tmp_path / "does_not_exist.pt"),
        DENTAL_MODEL_DEVICE="cpu",
    )
    assert svc.load_model(missing_settings, force_reload=True) is False
    assert svc.is_available is False
    assert svc.get_status_dict()["status"] == "model_unavailable"

    corrupt_file = tmp_path / "corrupt.pt"
    corrupt_file.write_bytes(b"corrupt")
    corrupt_settings = Settings(
        DENTAL_MODEL_PATH=str(corrupt_file),
        DENTAL_MODEL_DEVICE="cpu",
    )
    assert svc.load_model(corrupt_settings, force_reload=True) is False
    assert svc.is_available is False
    assert "corrupted" in svc.get_status_dict()["message"].lower()


def test_verified_phase7_metrics_endpoint(client: TestClient) -> None:
    resp = client.get("/api/v1/models/metrics")
    assert resp.status_code == 200
    data = resp.json()
    assert data["model_name"] == "YOLOv8s"
    assert data["model_version"] == "baseline_phase7"
    assert data["training_summary"]["epochs_completed"] == 69
    assert data["training_summary"]["best_epoch"] == 49
    assert data["test_metrics"]["overall"]["mAP50"] == 0.8066
    assert data["test_metrics"]["class_D"]["AP50"] == 0.9137
    assert data["test_metrics"]["class_d"]["AP50"] == 0.6994
    assert "AGPL-3.0" in data["license"]


def test_annotated_image_preserves_original_resolution_and_bytes(tmp_path: Path) -> None:
    src = tmp_path / "orig.png"
    raw = make_image_bytes("PNG", size=(400, 300), color=(240, 244, 248))
    src.write_bytes(raw)
    before_bytes = src.read_bytes()

    pred_dir = tmp_path / "predictions"
    filename, w, h = render_annotated_image(
        source_image_path=src,
        detections=[
            {"class_id": 0, "class_name": "D", "confidence": 0.89, "bbox_xyxy": [40, 50, 140, 150]},
            {"class_id": 1, "class_name": "d", "confidence": 0.72, "bbox_xyxy": [200, 80, 280, 180]},
        ],
        predictions_dir=pred_dir,
    )
    assert src.read_bytes() == before_bytes  # original completely untouched
    out_file = pred_dir / filename
    assert out_file.is_file()
    with Image.open(out_file) as im:
        assert im.size == (400, 300)
    assert (w, h) == (400, 300)


def test_mocked_inference_end_to_end_persistence_visualization_and_pdf(
    client: TestClient, test_settings: Settings, monkeypatch: Any
) -> None:
    """Tests real FastAPI + DB + Visualization + ReportLab flow with a mocked YOLO runtime."""
    fake_yolo = _FakeYOLO(
        names={0: "D", 1: "d"},
        detections=(
            [[10, 15, 60, 70], [65, 20, 115, 65], [5, 5, 20, 20]],
            [0, 1, 0],
            [0.89, 0.78, 0.12],  # 0.12 must be filtered out by threshold=0.25
        ),
    )

    monkeypatch.setattr(model_service, "_model", fake_yolo)
    monkeypatch.setattr(model_service, "_available", True)
    monkeypatch.setattr(model_service, "_status", "ready")
    monkeypatch.setattr(model_service, "_device", "cpu")
    monkeypatch.setattr(model_service, "_confidence_default", 0.25)
    monkeypatch.setattr(model_service, "_iou_default", 0.45)
    monkeypatch.setattr(model_service, "_imgsz", 640)
    monkeypatch.setattr(model_service, "_conf_upper_d", None)
    monkeypatch.setattr(model_service, "_conf_lower_d", None)
    monkeypatch.setattr(model_service, "_class_mapping", {0: "D", 1: "d"})
    monkeypatch.setattr(model_service, "_message", "Mocked test model loaded.")

    try:
        # Case + image upload
        case_id = client.post("/api/v1/cases", json={"title": "Mocked Phase 8 Flow"}).json()["id"]
        png_bytes = make_image_bytes("PNG", size=(120, 80))
        img = client.post(
            "/api/v1/images/upload",
            data={"case_id": str(case_id)},
            files={"file": ("tooth.png", png_bytes, "image/png")},
        ).json()

        # Run assessment
        resp = client.post("/api/v1/assessments", json={"image_id": img["id"], "case_id": case_id})
        assert resp.status_code == 201
        a = resp.json()
        assert a["status"] == "completed"
        assert a["model_available"] is True
        assert a["has_visualization"] is True
        pred = a["predictions"]
        assert pred["total_detections"] == 2  # 0.12 filtered out!
        assert pred["count_D"] == 1
        assert pred["count_d"] == 1
        assert pred["device"] == "cpu"
        assert pred["detections"][0]["class_name"] == "D"
        assert pred["detections"][0]["confidence"] == 0.89
        assert pred["detections"][1]["class_name"] == "d"

        # Visualization endpoint serves valid JPEG
        vis = client.get(f"/api/v1/assessments/{a['id']}/visualization")
        assert vis.status_code == 200
        assert vis.headers["content-type"] == "image/jpeg"
        assert vis.content[:3] == b"\xff\xd8\xff"

        # PDF embeds annotated visualization & real mocked predictions
        rep = client.post(
            "/api/v1/reports",
            json={"case_id": case_id, "assessment_id": a["id"], "include_original_image": True},
        )
        assert rep.status_code == 201
        assert rep.json()["includes_ai_predictions"] is True
        pdf_dl = client.get(f"/api/v1/reports/{rep.json()['id']}/download")
        assert pdf_dl.status_code == 200
        extracted = " ".join(" ".join((p.extract_text() or "") for p in PdfReader(io.BytesIO(pdf_dl.content)).pages).split())
        assert "89.0%" in extracted
        assert "78.0%" in extracted
        assert "Permanent-tooth category" in extracted
        assert "do not constitute a confirmed diagnosis" in extracted.lower()
    finally:
        # Ensure global singleton returns cleanly to honest unavailable state
        model_service._model = None
        model_service._available = False
        model_service._status = "model_unavailable"


def test_zero_detections_uses_safe_non_healthy_wording(
    client: TestClient, monkeypatch: Any
) -> None:
    fake_empty = _FakeYOLO(names={0: "D", 1: "d"}, detections=([], [], []))
    monkeypatch.setattr(model_service, "_model", fake_empty)
    monkeypatch.setattr(model_service, "_available", True)
    monkeypatch.setattr(model_service, "_status", "ready")
    monkeypatch.setattr(model_service, "_device", "cpu")
    monkeypatch.setattr(model_service, "_confidence_default", 0.25)
    monkeypatch.setattr(model_service, "_iou_default", 0.45)
    monkeypatch.setattr(model_service, "_imgsz", 640)
    monkeypatch.setattr(model_service, "_conf_upper_d", None)
    monkeypatch.setattr(model_service, "_conf_lower_d", None)
    monkeypatch.setattr(model_service, "_class_mapping", {0: "D", 1: "d"})
    try:
        img = client.post(
            "/api/v1/images/upload",
            files={"file": ("empty_pred.png", make_image_bytes("PNG", (100, 80)), "image/png")},
        ).json()
        resp = client.post("/api/v1/assessments", json={"image_id": img["id"]})
        assert resp.status_code == 201
        a = resp.json()
        assert a["predictions"]["total_detections"] == 0
        assert "does not indicate a healthy mouth" in a["summary"].lower()
    finally:
        model_service._model = None
        model_service._available = False
        model_service._status = "model_unavailable"
