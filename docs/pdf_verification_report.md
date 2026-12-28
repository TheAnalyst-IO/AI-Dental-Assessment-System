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

- Also added `keepWithNext=True` to `h2_style` in [report_service.py](../backend/app/services/report_service.py) so section headings stay attached to their following paragraph across page breaks.
- *Note:* These 4 deterministic cardinality checks use mocked YOLO boxes so every combination (`D`, `d`, `D+d`, `0`) is covered reproducibly; live real-checkpoint PDF generation (`0` detections on synthetic PNG) was verified separately in Phase 8.1 (`59,310` bytes, 2 pages).
