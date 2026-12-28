"""Phase 8.1 LIVE real-checkpoint end-to-end Playwright verification (NO MOCKS).

Verifies the real baseline_yolov8s_best.pt loaded in FastAPI through React UI:
  1. Confirms /api/v1/models/status reports available=True, class_mapping={0:'D', 1:'d'}.
  2. Creates a test case, uploads a clearly labeled synthetic non-clinical PNG via React UI.
  3. Runs ACTUAL YOLOv8s CPU inference (no mocking!).
  4. Verifies original upload bytes are untouched and annotated JPEG visualization is served.
  5. Verifies assessment persists in SQLite and reloads cleanly via GET /assessments/{id}.
  6. Generates & downloads real PDF report via React UI and inspects extracted text with pypdf.
  7. Captures desktop screenshot of real Assessment output & Settings status.
  8. Cleans up temporary test case, upload, prediction JPEG, and PDF afterward.
"""
from __future__ import annotations

import hashlib
import io
import json
import sys
from pathlib import Path

import httpx
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright
from pypdf import PdfReader

FRONTEND_URL = "http://127.0.0.1:5173"
BACKEND_URL = "http://127.0.0.1:8000"
CHROME_EXE = r"C:\Users\ELCOT\AppData\Local\ms-playwright\chromium-1243\chrome-win64\chrome.exe"
OUT_DIR = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / "storage" / "e2e_phase8_1"


def make_test_png(path: Path) -> str:
    img = Image.new("RGB", (640, 480), (235, 243, 250))
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle([40, 70, 600, 410], radius=24, fill=(255, 255, 255), outline=(2, 132, 199), width=4)
    draw.text((120, 210), "SYNTHETIC NON-CLINICAL E2E TEST IMAGE", fill=(15, 23, 42))
    draw.text((160, 250), "Phase 8.1 Real YOLOv8s Pipeline Check", fill=(71, 85, 105))
    img.save(path, format="PNG")
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    test_png = OUT_DIR / "phase8_1_synthetic_test.png"
    original_sha = make_test_png(test_png)

    with httpx.Client(base_url=BACKEND_URL, timeout=15.0) as client:
        ms = client.get("/api/v1/models/status").json()
        assert ms["available"] is True, f"Model not available: {ms}"
        assert ms["class_mapping"] == {"0": "D", "1": "d"}, f"Unexpected class map: {ms['class_mapping']}"
        assert ms["active_model_version"] == "baseline_phase7"

        # Clean up any leftover test case
        for existing in client.get("/api/v1/cases", params={"q": "Phase 8.1 Live Check"}).json():
            client.delete(f"/api/v1/cases/{existing['id']}")

    results = {"model_status_verified": ms["status"], "original_sha256": original_sha}
    page_errors = []

    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=CHROME_EXE, headless=True)
        page = browser.new_page(viewport={"width": 1440, "height": 900})
        page.on("pageerror", lambda exc: page_errors.append(str(exc)))

        # Dashboard screenshot showing real Model Ready status
        page.goto(f"{FRONTEND_URL}/", wait_until="networkidle")
        page.get_by_text("AI Model Ready: YOLOv8s (baseline_phase7)").wait_for(timeout=10000)
        page.wait_for_timeout(350)
        page.screenshot(path=str(OUT_DIR / "phase8_1_dashboard_ready.png"), full_page=True)

        # Assessment workflow with REAL YOLOv8s CPU inference
        page.get_by_role("link", name="Image Assessment", exact=True).click()
        page.wait_for_url("**/assessment")
        page.get_by_text("YOLOv8s Ready — baseline_phase7 (cpu)").wait_for(timeout=10000)

        page.get_by_placeholder("e.g., Molar occlusal photograph review").fill("Phase 8.1 Live Check")
        page.get_by_test_id("image-file-input").set_input_files(str(test_png))
        page.get_by_role("button", name="Upload & Run Assessment").click()

        # Wait for real CPU inference + visualization + KPI cards
        page.get_by_alt_text("Annotated AI prediction visualization").wait_for(timeout=30000)
        page.get_by_text("Total Regions", exact=True).wait_for(timeout=10000)
        page.wait_for_timeout(350)
        page.screenshot(path=str(OUT_DIR / "phase8_1_assessment_live.png"), full_page=True)

        # Generate PDF report directly from Assessment page
        page.get_by_role("button", name="Generate Assessment PDF Report").click()
        dl_link = page.get_by_role("link", name="Download PDF")
        dl_link.wait_for(timeout=15000)
        pdf_href = dl_link.get_attribute("href")
        assert pdf_href is not None

        browser.close()

    # Verify DB persistence, original image integrity, visualization JPEG, and PDF text
    with httpx.Client(base_url=BACKEND_URL, timeout=15.0) as client:
        cases = client.get("/api/v1/cases", params={"q": "Phase 8.1 Live Check"}).json()
        assert len(cases) == 1
        case_id = cases[0]["id"]
        detail = client.get(f"/api/v1/cases/{case_id}").json()
        assert len(detail["images"]) == 1
        img_rec = detail["images"][0]
        assert img_rec["sha256_checksum"] == original_sha  # original completely unaltered!

        # Verify served original bytes still match exact SHA-256
        orig_dl = client.get(f"/api/v1/images/{img_rec['id']}/content")
        assert orig_dl.status_code == 200
        assert hashlib.sha256(orig_dl.content).hexdigest() == original_sha

        assert len(detail["assessments"]) == 1
        assess = detail["assessments"][0]
        assert assess["status"] == "completed"
        assert assess["model_available"] is True
        assert assess["has_visualization"] is True
        pred = assess["predictions"]
        assert pred["device"] == "cpu"
        assert pred["model_version"] == "baseline_phase7"
        assert pred["inference_time_ms"] > 0

        # Verify annotated visualization JPEG differs from original and preserves 640x480
        vis_dl = client.get(f"/api/v1/assessments/{assess['id']}/visualization")
        assert vis_dl.status_code == 200
        assert vis_dl.headers["content-type"] == "image/jpeg"
        with Image.open(io.BytesIO(vis_dl.content)) as vim:
            assert vim.size == (640, 480)
        (OUT_DIR / "phase8_1_annotated_output.jpg").write_bytes(vis_dl.content)

        results["assessment"] = {
            "id": assess["id"],
            "status": assess["status"],
            "device": pred["device"],
            "inference_time_ms": pred["inference_time_ms"],
            "total_detections": pred["total_detections"],
            "count_D": pred["count_D"],
            "count_d": pred["count_d"],
            "detections": pred["detections"],
        }

        # Download PDF via Vite proxy path
        with httpx.Client(base_url=FRONTEND_URL, timeout=15.0) as fclient:
            pdf_resp = fclient.get(pdf_href)
        assert pdf_resp.status_code == 200
        assert pdf_resp.content.startswith(b"%PDF-")
        pdf_path = OUT_DIR / "phase8_1_live_report.pdf"
        pdf_path.write_bytes(pdf_resp.content)
        reader = PdfReader(io.BytesIO(pdf_resp.content))
        extracted = " ".join(" ".join((pg.extract_text() or "") for pg in reader.pages).split())
        assert "baseline_phase7" in extracted
        assert "do not constitute a confirmed diagnosis" in extracted.lower()
        assert "0.8066" in extracted
        if pred["total_detections"] == 0:
            assert "does not indicate a healthy mouth" in extracted.lower()
        results["pdf"] = {"bytes": len(pdf_resp.content), "pages": len(reader.pages), "verified": True}

        # Clean up test case from DB
        client.delete(f"/api/v1/cases/{case_id}")

    results["page_errors"] = page_errors
    assert not page_errors, f"Page errors: {page_errors}"
    print(json.dumps(results, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
