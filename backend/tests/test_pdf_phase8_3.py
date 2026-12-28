"""Phase 8.3 — PDF report verification tests across D-only, d-only, D+d, and zero-detection cases.

Tests ReportLab PDF generation, image embedding (original + annotated), prediction metadata,
confidence values, inference latency, device, model version, and Phase 8 clinical disclaimer.
Uses mocked YOLO outputs strictly to exercise every detection cardinality deterministically.
"""
from __future__ import annotations

import io
from typing import Any, List, Tuple

import pytest
from fastapi.testclient import TestClient
from pypdf import PdfReader

from app.services.model_service import model_service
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
    def __init__(self, detections: Tuple[list, list, list]) -> None:
        self.names = {0: "D", 1: "d"}
        self._detections = detections

    def to(self, _device: str) -> None:
        return None

    def predict(self, **_kwargs: Any) -> list:
        return [_FakeResult(_FakeBoxes(*self._detections))]


@pytest.mark.parametrize(
    "scenario,xyxy,cls_ids,confs,expected_D,expected_d,expected_substrings",
    [
        (
            "D_only",
            [[20, 20, 100, 90]],
            [0],
            [0.91],
            1,
            0,
            ["D (Permanent-tooth category): 1", "d (Primary-tooth category): 0", "91.0%"],
        ),
        (
            "d_only",
            [[30, 25, 110, 95]],
            [1],
            [0.74],
            0,
            1,
            ["D (Permanent-tooth category): 0", "d (Primary-tooth category): 1", "74.0%"],
        ),
        (
            "D_and_d",
            [[15, 15, 90, 85], [100, 20, 175, 90]],
            [0, 1],
            [0.88, 0.67],
            1,
            1,
            ["Total: 2", "D (Permanent-tooth category): 1", "d (Primary-tooth category): 1", "88.0%", "67.0%"],
        ),
        (
            "zero_detections",
            [],
            [],
            [],
            0,
            0,
            ["Total: 0", "does not indicate a healthy mouth"],
        ),
    ],
)
def test_pdf_report_all_detection_scenarios(
    client: TestClient,
    monkeypatch: Any,
    scenario: str,
    xyxy: list,
    cls_ids: list,
    confs: list,
    expected_D: int,
    expected_d: int,
    expected_substrings: List[str],
) -> None:
    fake_model = _FakeYOLO((xyxy, cls_ids, confs))
    monkeypatch.setattr(model_service, "_model", fake_model)
    monkeypatch.setattr(model_service, "_available", True)
    monkeypatch.setattr(model_service, "_status", "ready")
    monkeypatch.setattr(model_service, "_device", "cpu")
    monkeypatch.setattr(model_service, "_confidence_default", 0.25)
    monkeypatch.setattr(model_service, "_iou_default", 0.45)
    monkeypatch.setattr(model_service, "_imgsz", 640)
    monkeypatch.setattr(model_service, "_conf_upper_d", None)
    monkeypatch.setattr(model_service, "_conf_lower_d", None)
    monkeypatch.setattr(model_service, "_class_mapping", {0: "D", 1: "d"})
    monkeypatch.setattr(model_service, "_message", "Mocked scenario test model.")

    try:
        case = client.post(
            "/api/v1/cases",
            json={"title": f"PDF Scenario {scenario}", "description": "Phase 8.3 automated PDF check."},
        ).json()
        img = client.post(
            "/api/v1/images/upload",
            data={"case_id": str(case["id"])},
            files={"file": (f"{scenario}.png", make_image_bytes("PNG", (220, 140)), "image/png")},
        ).json()
        assess = client.post(
            "/api/v1/assessments",
            json={"image_id": img["id"], "case_id": case["id"]},
        ).json()

        assert assess["predictions"]["count_D"] == expected_D
        assert assess["predictions"]["count_d"] == expected_d

        rep = client.post(
            "/api/v1/reports",
            json={"case_id": case["id"], "assessment_id": assess["id"], "include_original_image": True},
        )
        assert rep.status_code == 201
        pdf_bytes = client.get(f"/api/v1/reports/{rep.json()['id']}/download").content
        assert pdf_bytes.startswith(b"%PDF-")

        reader = PdfReader(io.BytesIO(pdf_bytes))
        total_images_embedded = sum(len(pg.images) for pg in reader.pages)
        assert total_images_embedded >= 2, f"Expected original + annotated images embedded, got {total_images_embedded}"

        text = " ".join(" ".join((pg.extract_text() or "") for pg in reader.pages).split())
        # Common required metadata & safety checks
        assert case["case_reference"] in text
        assert "YOLOv8s (baseline_phase7)" in text
        assert "Device: cpu" in text
        assert "Confidence Threshold: 0.25" in text
        assert "Inference Time:" in text
        assert "ms" in text
        assert "0.8066" in text
        assert "do not constitute a confirmed diagnosis" in text.lower()

        for expected in expected_substrings:
            assert expected.lower() in text.lower(), f"[{scenario}] Missing '{expected}' in PDF text"

        # Phase 8.6.1 safety check: no unsupported decay-stage or case-linked treatment content
        forbidden_phrases = [
            "possible early-stage decay",
            "educational treatment-planning information",
            "fluoride-based remineralization",
            "general care considerations",
        ]
        for forbidden in forbidden_phrases:
            assert forbidden not in text.lower(), f"[{scenario}] Forbidden wording remained in PDF: '{forbidden}'"
    finally:
        model_service._model = None
        model_service._available = False
        model_service._status = "model_unavailable"
