"""Backend API and security verification tests."""
from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.core.security import resolve_within_directory, sanitize_display_filename
from tests.conftest import make_image_bytes


def test_health_and_honest_model_status(client: TestClient) -> None:
    health = client.get("/api/v1/health")
    assert health.status_code == 200
    body = health.json()
    assert body["status"] == "ok"
    assert body["database_connected"] is True
    assert body["ai_model_available"] is False
    assert "do not constitute a confirmed diagnosis" in body["disclaimer"].lower()

    model_status = client.get("/api/v1/models/status")
    assert model_status.status_code == 200
    m = model_status.json()
    assert m["available"] is False
    assert m["status"] == "model_unavailable"
    assert m["evaluation_metrics"] is None


def test_dashboard_empty_state_has_zero_fake_stats(client: TestClient) -> None:
    resp = client.get("/api/v1/dashboard/summary")
    assert resp.status_code == 200
    data = resp.json()
    assert data["total_cases"] == 0
    assert data["total_images"] == 0
    assert data["total_assessments"] == 0
    assert data["total_virtual_cases"] == 4
    assert data["ai_model"]["available"] is False
    assert data["recent_cases"] == []


def test_virtual_cases_and_treatment_info_are_labeled_and_sourced(client: TestClient) -> None:
    vc_resp = client.get("/api/v1/virtual-cases")
    assert vc_resp.status_code == 200
    vc_list = vc_resp.json()
    assert len(vc_list) == 4
    assert all(item["is_simulated"] is True for item in vc_list)

    ti_resp = client.get("/api/v1/treatment-info")
    assert ti_resp.status_code == 200
    ti_list = ti_resp.json()
    assert len(ti_list) == 4
    for info in ti_list:
        assert info["source_url"].startswith("https://")
        assert len(info["general_care_options"]) >= 1
        assert len(info["professional_pathway"]) >= 1
        assert "do not constitute a confirmed diagnosis" in info["safety_disclaimer"].lower()


def test_case_crud_search_filter_and_notes(client: TestClient) -> None:
    created = client.post(
        "/api/v1/cases",
        json={"title": "Academic Molar Study", "description": "Lower left molar occlusal review"},
    )
    assert created.status_code == 201
    case = created.json()
    case_id = case["id"]
    assert case["case_reference"].startswith("CASE-")
    assert case["status"] == "draft"

    # Search
    search = client.get("/api/v1/cases", params={"q": "Molar"})
    assert search.status_code == 200
    assert len(search.json()) == 1

    # Invalid status rejected
    bad_filter = client.get("/api/v1/cases", params={"status": "confirmed_cavity"})
    assert bad_filter.status_code == 400

    # Update
    updated = client.patch(f"/api/v1/cases/{case_id}", json={"status": "reviewed"})
    assert updated.status_code == 200
    assert updated.json()["status"] == "reviewed"

    # Notes
    note_resp = client.post(
        f"/api/v1/cases/{case_id}/notes",
        json={"author_label": "Student Reviewer", "note_text": "Educational note only."},
    )
    assert note_resp.status_code == 201
    note_id = note_resp.json()["id"]

    detail = client.get(f"/api/v1/cases/{case_id}")
    assert detail.status_code == 200
    assert len(detail.json()["notes"]) == 1

    assert client.delete(f"/api/v1/cases/{case_id}/notes/{note_id}").status_code == 204
    assert client.delete(f"/api/v1/cases/{case_id}").status_code == 204
    assert client.get(f"/api/v1/cases/{case_id}").status_code == 404


def test_valid_image_upload_streaming_and_model_unavailable_assessment(client: TestClient) -> None:
    case_id = client.post("/api/v1/cases", json={"title": "Upload Workflow Test"}).json()["id"]
    png_bytes = make_image_bytes("PNG", size=(120, 80))

    upload = client.post(
        "/api/v1/images/upload",
        data={"case_id": str(case_id)},
        files={"file": ("../../evil name?.png", png_bytes, "image/png")},
    )
    assert upload.status_code == 201
    img = upload.json()
    assert img["width_px"] == 120
    assert img["height_px"] == 80
    assert img["content_type"] == "image/png"
    assert ".." not in img["original_filename"]
    assert "/" not in img["original_filename"]
    assert img["stored_filename"].endswith(".png")

    content_resp = client.get(f"/api/v1/images/{img['id']}/content")
    assert content_resp.status_code == 200
    assert content_resp.headers["content-type"] == "image/png"
    assert content_resp.content == png_bytes

    assessment_resp = client.post(
        "/api/v1/assessments",
        json={"image_id": img["id"], "case_id": case_id, "confidence_threshold": 0.3},
    )
    assert assessment_resp.status_code == 201
    assessment = assessment_resp.json()
    assert assessment["status"] == "model_unavailable"
    assert assessment["predictions"] is None
    assert assessment["model_version_id"] is None
    assert "not yet available" in assessment["summary"].lower()

    summary = client.get("/api/v1/dashboard/summary").json()
    assert summary["total_cases"] == 1
    assert summary["total_images"] == 1
    assert summary["total_assessments"] == 1


def test_invalid_uploads_are_rejected(client: TestClient) -> None:
    # Unsupported extension
    resp_ext = client.post(
        "/api/v1/images/upload",
        files={"file": ("notes.txt", b"hello", "text/plain")},
    )
    assert resp_ext.status_code == 400

    # Disguised non-image payload with image extension & MIME
    resp_fake = client.post(
        "/api/v1/images/upload",
        files={"file": ("spoof.jpg", b"NOT A REAL JPEG", "image/jpeg")},
    )
    assert resp_fake.status_code == 400

    # Empty image
    resp_empty = client.post(
        "/api/v1/images/upload",
        files={"file": ("empty.png", b"", "image/png")},
    )
    assert resp_empty.status_code == 400

    # Oversized upload (> 1 MB test limit)
    huge_payload = b"\x00" * (1024 * 1024 + 128)
    resp_big = client.post(
        "/api/v1/images/upload",
        files={"file": ("huge.jpg", huge_payload, "image/jpeg")},
    )
    assert resp_big.status_code == 413


def test_security_path_helpers(tmp_path: Path) -> None:
    assert sanitize_display_filename("../../etc/passwd.png") == "passwd.png"
    safe = resolve_within_directory(tmp_path, "abc123.png")
    assert safe.parent == tmp_path.resolve()
    with pytest.raises(ValueError):
        resolve_within_directory(tmp_path, "../escape.png")
    with pytest.raises(ValueError):
        resolve_within_directory(tmp_path, str(tmp_path / "abs.png"))


def test_pdf_report_generation_metadata_and_download(client: TestClient) -> None:
    case = client.post(
        "/api/v1/cases",
        json={"title": "Report Generation Case", "description": "Testing honest unavailable AI state"},
    ).json()
    case_id = case["id"]

    # Attach an image, an unavailable assessment, and a note
    png_bytes = make_image_bytes("PNG", size=(100, 75))
    img = client.post(
        "/api/v1/images/upload",
        data={"case_id": str(case_id)},
        files={"file": ("sample_tooth.png", png_bytes, "image/png")},
    ).json()
    assessment = client.post(
        "/api/v1/assessments",
        json={"image_id": img["id"], "case_id": case_id},
    ).json()
    client.post(
        f"/api/v1/cases/{case_id}/notes",
        json={"author_label": "Academic Reviewer", "note_text": "Note included in report."},
    )

    # Create PDF report
    created = client.post(
        "/api/v1/reports",
        json={
            "case_id": case_id,
            "assessment_id": assessment["id"],
            "include_original_image": True,
            "condition_key": "early_caries",
        },
    )
    assert created.status_code == 201
    report = created.json()
    assert report["case_id"] == case_id
    assert report["assessment_id"] == assessment["id"]
    assert report["includes_ai_predictions"] is False
    assert report["file_size_bytes"] > 500
    assert report["report_filename"].endswith(".pdf")
    assert "relative_storage_path" not in report  # internal paths never exposed

    # Fetch metadata & list
    meta = client.get(f"/api/v1/reports/{report['id']}")
    assert meta.status_code == 200
    assert meta.json()["id"] == report["id"]

    listed = client.get("/api/v1/reports", params={"case_id": case_id})
    assert listed.status_code == 200
    assert len(listed.json()) == 1

    # Download valid PDF binary
    dl = client.get(f"/api/v1/reports/{report['id']}/download")
    assert dl.status_code == 200
    assert dl.headers["content-type"] == "application/pdf"
    assert dl.content.startswith(b"%PDF-")

    # Dashboard report counter increments honestly
    summary = client.get("/api/v1/dashboard/summary").json()
    assert summary["total_reports"] == 1


def test_pdf_report_error_handling(client: TestClient) -> None:
    missing_case = client.post("/api/v1/reports", json={"case_id": 99999})
    assert missing_case.status_code == 404
    assert client.get("/api/v1/reports/99999").status_code == 404
    assert client.get("/api/v1/reports/99999/download").status_code == 404

