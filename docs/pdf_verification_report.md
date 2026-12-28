# PDF Report Verification Report — Phase 8.3

**Date:** `2026-12-28`  
**Test Suite:** [test_pdf_phase8_3.py](../backend/tests/test_pdf_phase8_3.py)  
**Result:** **`4 / 4 PASSED`** (inside full `19 / 19` backend `pytest` run)

---

## Scenarios Verified

| Scenario | GT / Mocked Input | Embedded Images (`>= 2`) | Counts (`D` / `d`) | Confidence / Latency | Model & Device | Threshold | Disclaimer | Result |
| --- | --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`D_only`** | 1 `D` box (`0.91`) | Verified (orig + annotated) | `1 / 0` | `91.0%` + `ms` | `YOLOv8s (baseline_phase7)`, `cpu` | `0.25` | Exact Phase 8 | **PASS** |
| **`d_only`** | 1 `d` box (`0.74`) | Verified (orig + annotated) | `0 / 1` | `74.0%` + `ms` | `YOLOv8s (baseline_phase7)`, `cpu` | `0.25` | Exact Phase 8 | **PASS** |
| **`D_and_d`** | 1 `D` (`0.88`) + 1 `d` (`0.67`) | Verified (orig + annotated) | `1 / 1` | `88.0%`, `67.0%` + `ms` | `YOLOv8s (baseline_phase7)`, `cpu` | `0.25` | Exact Phase 8 | **PASS** |
| **`zero_detections`** | 0 boxes | Verified (orig + annotated) | `0 / 0` | `ms` + non-healthy note | `YOLOv8s (baseline_phase7)`, `cpu` | `0.25` | Exact Phase 8 | **PASS** |

- Added `keepWithNext=True` to `h2_style` in [report_service.py](../backend/app/services/report_service.py), removed the case-linked `"Educational Treatment-Planning Information (Non-Prescriptive)"` / `"Possible Early-Stage Decay"` section (Phase 8.6.1), wrapped metadata values in `Paragraph`, and widened the `Model Confidence` column (`3.1 cm`).
- Programmatic forbidden-phrase check (`possible early-stage decay`, `educational treatment-planning information`, `fluoride`, `remineralization`, `general care considerations`): **`[]` (0 hits)** on all 4 PDFs generated at `E:\dental_tmp\pdf_verify\` and on the live Phase 9 E2E PDF (`E:\dental_tmp\phase9_e2e\phase8_1_live_report.pdf`).
- Visually inspected every page of `D_and_d.pdf`, `zero_detections.pdf`, and `phase8_1_live_report.pdf`: clean typography, zero overlapping text, exact `D`/`d` casing, crisp legends, and intact disclaimer box.
