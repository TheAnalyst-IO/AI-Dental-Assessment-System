"""Comprehensive Phase 5 live Playwright E2E, visual, PDF, and security verification.

Requires running backend (http://127.0.0.1:8000) and frontend (http://127.0.0.1:5173).
"""
from __future__ import annotations

import io
import json
import sys
from pathlib import Path
from typing import Dict, List

import httpx
from PIL import Image, ImageDraw
from playwright.sync_api import Page, sync_playwright
from pypdf import PdfReader

FRONTEND_URL = "http://127.0.0.1:5173"
BACKEND_URL = "http://127.0.0.1:8000"
CHROME_EXE = r"C:\Users\ELCOT\AppData\Local\ms-playwright\chromium-1243\chrome-win64\chrome.exe"
SCREENSHOT_DIR = Path(
    sys.argv[1]
    if len(sys.argv) > 1
    else Path(__file__).resolve().parents[1] / "storage" / "e2e_screenshots"
)


def make_sample_png(path: Path) -> None:
    img = Image.new("RGB", (640, 420), (235, 243, 250))
    draw = ImageDraw.Draw(img)
    # Clean non-clinical synthetic academic placeholder graphic labeled clearly
    draw.rounded_rectangle([40, 60, 600, 360], radius=24, fill=(255, 255, 255), outline=(2, 132, 199), width=4)
    for i in range(6):
        x0 = 85 + i * 80
        draw.rounded_rectangle([x0, 150, x0 + 62, 260], radius=16, fill=(241, 245, 249), outline=(148, 163, 184), width=3)
    draw.text((150, 95), "SYNTHETIC E2E TEST IMAGE (NON-CLINICAL)", fill=(15, 23, 42))
    draw.text((195, 295), "Phase 5 Integration Verification", fill=(71, 85, 105))
    img.save(path, format="PNG")


def check_no_overflow(page: Page, label: str, issues: List[str]) -> None:
    dims = page.evaluate("() => ({ sw: document.documentElement.scrollWidth, iw: window.innerWidth })")
    if dims["sw"] > dims["iw"] + 2:
        issues.append(f"OVERFLOW [{label}]: scrollWidth={dims['sw']} > innerWidth={dims['iw']}")


def run_security_api_checks(results: Dict[str, object]) -> None:
    sec: Dict[str, object] = {}
    with httpx.Client(base_url=BACKEND_URL, timeout=15.0) as client:
        r_health = client.get("/api/v1/health")
        sec["health_status"] = r_health.status_code
        assert r_health.status_code == 200 and r_health.json()["database_connected"] is True
        assert r_health.json()["ai_model_available"] is False

        # Unsupported format
        r_bad_ext = client.post(
            "/api/v1/images/upload",
            files={"file": ("payload.txt", b"hello world", "text/plain")},
        )
        sec["unsupported_ext_status"] = r_bad_ext.status_code
        assert r_bad_ext.status_code == 400

        # Empty upload
        r_empty = client.post(
            "/api/v1/images/upload",
            files={"file": ("empty.png", b"", "image/png")},
        )
        sec["empty_upload_status"] = r_empty.status_code
        assert r_empty.status_code == 400

        # Oversized upload (> 10 MB)
        r_big = client.post(
            "/api/v1/images/upload",
            files={"file": ("big.jpg", b"\x00" * (10 * 1024 * 1024 + 1024), "image/jpeg")},
        )
        sec["oversized_status"] = r_big.status_code
        assert r_big.status_code == 413

        # Disguised non-image payload
        r_spoof = client.post(
            "/api/v1/images/upload",
            files={"file": ("fake.jpg", b"not a jpeg", "image/jpeg")},
        )
        sec["spoofed_image_status"] = r_spoof.status_code
        assert r_spoof.status_code == 400

        # Nonexistent case & report IDs
        r_case_404 = client.get("/api/v1/cases/999999")
        r_rep_404 = client.get("/api/v1/reports/999999")
        r_rep_dl_404 = client.get("/api/v1/reports/999999/download")
        sec["case_404"] = r_case_404.status_code
        sec["report_meta_404"] = r_rep_404.status_code
        sec["report_dl_404"] = r_rep_dl_404.status_code
        assert r_case_404.status_code == 404
        assert r_rep_404.status_code == 404
        assert r_rep_dl_404.status_code == 404

        # Ensure internal paths are not leaked in error responses
        for resp in (r_bad_ext, r_case_404, r_rep_404, r_rep_dl_404):
            body_text = resp.text.lower()
            assert "c:\\" not in body_text and "c:/" not in body_text, f"Leaked path in {resp.text}"

        # Direct path traversal attempt on URL
        r_trav = client.get("/api/v1/images/../../backend/app/main.py")
        sec["traversal_url_status"] = r_trav.status_code
        assert r_trav.status_code in (400, 404, 422)

    results["security_api_checks"] = sec


def main() -> int:
    SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)
    sample_png = SCREENSHOT_DIR / "sample_synthetic_test.png"
    make_sample_png(sample_png)

    console_errors: List[str] = []
    page_errors: List[str] = []
    failed_requests: List[str] = []
    overflow_issues: List[str] = []
    results: Dict[str, object] = {"workflows": {}, "screenshots": []}

    # Wait briefly / confirm Vite proxy works
    with httpx.Client(timeout=15.0) as client:
        proxy_health = client.get(f"{FRONTEND_URL}/api/v1/health")
        assert proxy_health.status_code == 200, f"Vite proxy failed: {proxy_health.status_code}"
        results["vite_proxy_health"] = proxy_health.json()["status"]

    run_security_api_checks(results)

    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=CHROME_EXE, headless=True)
        context = browser.new_context(viewport={"width": 1440, "height": 900})
        page = context.new_page()

        page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
        page.on("pageerror", lambda exc: page_errors.append(str(exc)))
        page.on(
            "response",
            lambda resp: failed_requests.append(f"{resp.status} {resp.url}")
            if resp.status >= 400 and "999999" not in resp.url
            else None,
        )

        # Verify clean empty state after deleting any prior E2E test cases
        with httpx.Client(base_url=BACKEND_URL, timeout=10.0) as client:
            for existing in client.get("/api/v1/cases", params={"q": "E2E Dental Study Case"}).json():
                client.delete(f"/api/v1/cases/{existing['id']}")

        # --- Workflow A: Dashboard (initial empty state) & Create Case ---
        page.goto(f"{FRONTEND_URL}/", wait_until="networkidle")
        page.get_by_text("AI Model Not Yet Available", exact=True).wait_for(timeout=10000)
        page.wait_for_timeout(400)  # allow Recharts animation to settle
        check_no_overflow(page, "desktop/dashboard", overflow_issues)
        page.screenshot(path=str(SCREENSHOT_DIR / "01_dashboard_desktop.png"), full_page=True)
        results["screenshots"].append("01_dashboard_desktop.png")

        # Create a dental case on Case History page
        page.get_by_role("link", name="Case History").click()
        page.wait_for_url("**/cases")
        page.get_by_role("button", name="New Case").click()
        page.get_by_placeholder("e.g., Lower Molar Demonstration Case").fill("E2E Dental Study Case")
        page.get_by_placeholder("Brief non-identifying academic description...").fill(
            "Phase 5 end-to-end persistence verification case."
        )
        page.get_by_role("button", name="Create Case").click()
        page.get_by_text("E2E Dental Study Case").first.wait_for(timeout=10000)
        check_no_overflow(page, "desktop/cases", overflow_issues)
        page.screenshot(path=str(SCREENSHOT_DIR / "02_cases_desktop.png"), full_page=True)
        results["screenshots"].append("02_cases_desktop.png")

        # Verify persisted via backend API and capture case ID + ref
        with httpx.Client(base_url=BACKEND_URL, timeout=10.0) as client:
            cases_list = client.get("/api/v1/cases", params={"q": "E2E Dental Study Case"}).json()
            assert len(cases_list) >= 1
            created_case_id = cases_list[0]["id"]
            created_case_ref = cases_list[0]["case_reference"]

        # Confirm dashboard reflects updated real count
        page.get_by_role("link", name="Dashboard").click()
        page.wait_for_url(f"{FRONTEND_URL}/")
        page.get_by_text(created_case_ref).wait_for(timeout=10000)
        results["workflows"]["A_create_case_and_dashboard"] = {
            "passed": True,
            "case_id": created_case_id,
            "case_reference": created_case_ref,
        }

        # --- Workflow B: Image Upload & Honest Model Unavailable Assessment ---
        page.get_by_role("link", name="Image Assessment", exact=True).click()
        page.wait_for_url("**/assessment")
        page.get_by_text("AI Model Not Yet Available — Honest Unavailable State Active", exact=True).wait_for(timeout=10000)

        # First test client-side invalid file rejection in UI
        txt_file = SCREENSHOT_DIR / "invalid_test.txt"
        txt_file.write_text("not an image", encoding="utf-8")
        page.get_by_test_id("image-file-input").set_input_files(str(txt_file))
        page.get_by_role("alert").wait_for(timeout=5000)
        invalid_msg = page.get_by_role("alert").inner_text()
        assert "Unsupported image format" in invalid_msg

        # Attach valid synthetic PNG to our created case and submit
        page.locator("select").select_option(str(created_case_id))
        page.get_by_test_id("image-file-input").set_input_files(str(sample_png))
        page.get_by_role("button", name="Upload & Run Assessment").click()
        page.get_by_text("No AI Prediction Generated (Model Unavailable)").wait_for(timeout=15000)
        check_no_overflow(page, "desktop/assessment", overflow_issues)
        page.screenshot(path=str(SCREENSHOT_DIR / "03_assessment_desktop.png"), full_page=True)
        results["screenshots"].append("03_assessment_desktop.png")

        # Confirm metadata & honest null predictions persisted in DB
        with httpx.Client(base_url=BACKEND_URL, timeout=10.0) as client:
            detail_json = client.get(f"/api/v1/cases/{created_case_id}").json()
            assert len(detail_json["images"]) == 1
            assert detail_json["images"][0]["width_px"] == 640
            assert detail_json["images"][0]["height_px"] == 420
            assert len(detail_json["assessments"]) == 1
            assert detail_json["assessments"][0]["status"] == "model_unavailable"
            assert detail_json["assessments"][0]["predictions"] is None
        results["workflows"]["B_upload_and_honest_assessment"] = {
            "passed": True,
            "invalid_ui_error": invalid_msg,
            "stored_image_dims": "640x420",
            "assessment_status": "model_unavailable",
        }

        # --- Workflow C: Interactive 2D Virtual Dental Simulation ---
        page.get_by_role("link", name="Virtual Simulation", exact=True).click()
        page.wait_for_url("**/simulation")
        page.get_by_text("Simulated / Educational Examples Only").wait_for(timeout=10000)
        page.get_by_role("button", name="Tooth 26: Upper Left First Molar").click()
        page.get_by_text("Tooth 26 — Upper Left First Molar").wait_for(timeout=5000)
        page.get_by_text("Early-Stage Enamel Change on Molar").click()
        page.get_by_text("Tooth 36 — Lower Left First Molar").wait_for(timeout=5000)
        check_no_overflow(page, "desktop/simulation", overflow_issues)
        page.screenshot(path=str(SCREENSHOT_DIR / "04_simulation_desktop.png"), full_page=True)
        results["screenshots"].append("04_simulation_desktop.png")
        results["workflows"]["C_virtual_simulation"] = {"passed": True}

        # --- Workflow D: Treatment Planning & Add Case Note ---
        page.get_by_role("link", name="Treatment Planning", exact=True).click()
        page.wait_for_url("**/treatment")
        page.get_by_text("Professional Dental Assessment Required").wait_for(timeout=10000)
        source_href = page.get_by_role("link", name="Open verified source").get_attribute("href")
        assert source_href and source_href.startswith("https://")
        page.locator("form select").select_option(str(created_case_id))
        page.get_by_placeholder("Record questions for professional dental review...").fill(
            "E2E verified note: questions for dentist review."
        )
        page.get_by_role("button", name="Save Note").click()
        page.get_by_text("Educational note saved to selected case.").wait_for(timeout=10000)
        check_no_overflow(page, "desktop/treatment", overflow_issues)
        page.screenshot(path=str(SCREENSHOT_DIR / "05_treatment_desktop.png"), full_page=True)
        results["screenshots"].append("05_treatment_desktop.png")
        results["workflows"]["D_treatment_and_note"] = {"passed": True, "source_url": source_href}

        # --- Case Details Page ---
        page.goto(f"{FRONTEND_URL}/cases/{created_case_id}", wait_until="networkidle")
        page.get_by_text("E2E verified note: questions for dentist review.").wait_for(timeout=10000)
        check_no_overflow(page, "desktop/case_detail", overflow_issues)
        page.screenshot(path=str(SCREENSHOT_DIR / "06_case_detail_desktop.png"), full_page=True)
        results["screenshots"].append("06_case_detail_desktop.png")

        # --- Workflow E: Reports Generation & PDF Binary Verification ---
        page.get_by_role("link", name="Reports", exact=True).click()
        page.wait_for_url("**/reports")
        page.locator("form select").select_option(str(created_case_id))
        page.get_by_role("button", name="Generate PDF").click()
        page.get_by_text("PDF generated", exact=True).wait_for(timeout=15000)
        check_no_overflow(page, "desktop/reports", overflow_issues)
        page.screenshot(path=str(SCREENSHOT_DIR / "07_reports_desktop.png"), full_page=True)
        results["screenshots"].append("07_reports_desktop.png")

        dl_href = page.get_by_role("link", name="Download").first.get_attribute("href")
        assert dl_href is not None
        with httpx.Client(base_url=FRONTEND_URL, timeout=15.0) as client:
            pdf_resp = client.get(dl_href)
            assert pdf_resp.status_code == 200
            assert pdf_resp.headers["content-type"] == "application/pdf"
            assert pdf_resp.content.startswith(b"%PDF-")
            reader = PdfReader(io.BytesIO(pdf_resp.content))
            extracted = " ".join(" ".join((pg.extract_text() or "") for pg in reader.pages).split())
            assert created_case_ref in extracted, "Case reference missing from PDF"
            assert "E2E Dental Study Case" in extracted, "Case title missing from PDF"
            assert "E2E verified note" in extracted, "Note missing from PDF"
            assert "AI Output Unavailable" in extracted, "Unavailable state missing from PDF"
            assert "does not provide clinical diagnoses" in extracted.lower()
            pdf_out = SCREENSHOT_DIR / "generated_e2e_report.pdf"
            pdf_out.write_bytes(pdf_resp.content)
        results["workflows"]["E_pdf_report"] = {
            "passed": True,
            "bytes": len(pdf_resp.content),
            "pages": len(reader.pages),
            "contains_case_ref": True,
            "contains_unavailable_notice": True,
            "contains_note": True,
            "contains_disclaimer": True,
        }

        # --- Research & Settings ---
        page.get_by_role("link", name="Research & Dataset", exact=True).click()
        page.wait_for_url("**/research")
        page.get_by_text("Verified Peer-Reviewed Literature").wait_for(timeout=10000)
        check_no_overflow(page, "desktop/research", overflow_issues)
        page.screenshot(path=str(SCREENSHOT_DIR / "08_research_desktop.png"), full_page=True)
        results["screenshots"].append("08_research_desktop.png")

        page.get_by_role("link", name="Settings", exact=True).click()
        page.wait_for_url("**/settings")
        page.get_by_text("Backend API Health").wait_for(timeout=10000)
        check_no_overflow(page, "desktop/settings", overflow_issues)
        page.screenshot(path=str(SCREENSHOT_DIR / "09_settings_desktop.png"), full_page=True)
        results["screenshots"].append("09_settings_desktop.png")

        # --- Invalid Case ID UI check ---
        page.goto(f"{FRONTEND_URL}/cases/999999", wait_until="networkidle")
        page.get_by_text("Case could not be loaded").wait_for(timeout=10000)
        results["invalid_case_ui"] = True

        # --- Mobile Viewport Checks (390x844) ---
        mob_ctx = browser.new_context(viewport={"width": 390, "height": 844})
        mob_page = mob_ctx.new_page()
        for route, name in [
            ("/", "10_dashboard_mobile.png"),
            ("/assessment", "11_assessment_mobile.png"),
            ("/simulation", "12_simulation_mobile.png"),
        ]:
            mob_page.goto(f"{FRONTEND_URL}{route}", wait_until="networkidle")
            mob_page.wait_for_timeout(350)
            check_no_overflow(mob_page, f"mobile{route}", overflow_issues)
            mob_page.screenshot(path=str(SCREENSHOT_DIR / name), full_page=True)
            results["screenshots"].append(name)

        # Open mobile drawer test
        mob_page.goto(f"{FRONTEND_URL}/", wait_until="networkidle")
        mob_page.get_by_role("button", name="Open navigation").click()
        mob_page.get_by_role("link", name="Research & Dataset").wait_for(timeout=5000)
        mob_ctx.close()

        # --- Backend Unavailable UI State (simulated via route abort) ---
        err_ctx = browser.new_context(viewport={"width": 1280, "height": 720})
        err_page = err_ctx.new_page()
        err_page.route("**/api/v1/dashboard/summary", lambda route: route.abort())
        err_page.goto(f"{FRONTEND_URL}/", wait_until="domcontentloaded")
        err_page.get_by_text("Backend connection unavailable").wait_for(timeout=10000)
        results["backend_unavailable_ui"] = True
        err_ctx.close()

        browser.close()

    results["console_errors"] = console_errors
    results["page_errors"] = page_errors
    results["failed_requests"] = failed_requests
    results["overflow_issues"] = overflow_issues

    print(json.dumps(results, indent=2))
    return 0 if (not page_errors and not overflow_issues) else 1


if __name__ == "__main__":
    raise SystemExit(main())
