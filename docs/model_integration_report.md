# Model Integration Report — Phase 8.1 (Live Checkpoint Verified)

**Status:** **LIVE CHECKPOINT VERIFIED — REAL YOLOv8s CPU INFERENCE OPERATIONAL**  
**Last Updated:** `2026-12-28`

---

## 1. Verified Real Checkpoint & Environment

| Property | Verified Value |
| --- | --- |
| Checkpoint path | `ai_model/models/baseline_yolov8s_best.pt` |
| File size | **`22,522,858` bytes (`21.48 MiB`)** |
| SHA-256 checksum | **`8d41fd991c51af1cea18afa60a6cb6a0ab717d1e509ccca66fe3b20be4280086`** |
| Class mapping (`model.names`) | **`{0: 'D', 1: 'd'}`** (`0 = D` permanent, `1 = d` primary) |
| Python | `3.9.13` |
| PyTorch / torchvision | `2.8.0+cpu` / `0.23.0+cpu` (CUDA available: `False`) |
| Ultralytics | **`8.4.262`** (AGPL-3.0) |
| FastAPI `/api/v1/models/status` | **`available: true`**, `status: "ready"`, `load_time_ms: 57.3` |
| Disk free after install (`C:`) | **`0.54 GB`** (installed via `--no-cache-dir --no-deps` using ~`15 MB` total) |

---

## 2. Verified Phase 7 Baseline Training & Test Metrics (Unmodified)

- **Architecture:** YOLOv8s (pretrained init, 69 epochs, best epoch `49`, imgsz `640`, Tesla T4, seed `42`)

| Subset | Precision | Recall | mAP@0.5 / AP@0.5 | mAP@0.5:0.95 / AP@0.5:0.95 |
| --- | ---: | ---: | ---: | ---: |
| **Overall** | `0.7790` | `0.7681` | `0.8066` | `0.6416` |
| **Class `D` (Permanent)** | `0.8424` | `0.8695` | `0.9137` | `0.7223` |
| **Class `d` (Primary)** | `0.7157` | `0.6667` | `0.6994` | `0.5608` |

---

## 3. Actual Local CPU Inference Benchmark (`baseline_yolov8s_best.pt`)

Measured on `1280×960` RGB PNG at `imgsz=640`, `conf=0.25`, `iou=0.45`, `device=cpu`, 5 timed runs after warm-up:

| Configuration | Load Time | Warm-up | Avg Latency | Min / Max | Peak RSS |
| --- | ---: | ---: | ---: | ---: | ---: |
| `mkldnn=False` *(production FastAPI setting)* | **`61.4 ms`** | `513.9 ms` | **`429.2 ms`** | `406.8 / 472.0 ms` | **`378.2 MB`** |
| `mkldnn=True` *(standalone CLI reference only — crashed inside FastAPI worker threads)* | `69.6 ms` | `521.7 ms` | `261.9 ms` | `249.4 / 291.2 ms` | `351.1 MB` |

---

## 4. Real Bugs Found & Fixed During Phase 8.1 Live Verification

1. **PyTorch oneDNN/MKLDNN crash inside FastAPI worker threads:** Live unmocked inference failed with `RuntimeError: could not create a primitive` in `F.conv2d`. Fixed in [model_service.py](../backend/app/services/model_service.py) by setting `torch.backends.mkldnn.enabled = False` on CPU during both model load and inference.
2. **Inconsistent derived flags on `GET /api/v1/cases/{id}`:** Nested assessments omitted `model_available` and `has_visualization` flags populated only by `assessments.py`. Fixed globally via `@model_validator(mode="after")` on `AssessmentRead` in [api.py](../backend/app/schemas/api.py).

---

## 5. Phase 8.6 PDF & UI Corrections Applied

- **PDF decay-stage / treatment-planning removal:** Removed automatic case-linked `"Educational Treatment-Planning Information (Non-Prescriptive)"` and `"Possible Early-Stage Decay — Educational Information"` sections from [report_service.py](../backend/app/services/report_service.py) (previously visible in `CASE-2026-52B728E4`). Enforced via regression assertions in `backend/tests/test_pdf_phase8_3.py`.
- **`D`/`d` casing preservation:** Removed Tailwind `uppercase` from KPI labels in `AssessmentPage.tsx` so `Class d (Prim.)` displays lowercase `d`; aligned `D / d` order in `DashboardPage.tsx` and `verifiedResearch.ts`.
- **Stale helper text & Research page:** Updated `AssessmentPage.tsx`, `DashboardPage.tsx`, `ReportsPage.tsx`, `SettingsPage.tsx`, and `ResearchPage.tsx` to reflect the trained `baseline_phase7` YOLOv8s model with test and Phase 8.4 validation metrics kept strictly separate.
- **Disk safety:** `C:` has `~0.46 GB` free (`D:` `2.32 GB`, `E:` `2.20 GB`). Use `E:\dental_tmp\` for temporary outputs and test caches.

## 6. Remaining Limitations

- **Genuine clinical photograph visual check:** No unannotated `clean_dataset/valid/` photograph is stored locally (`phase8_real_dental_samples.zip` awaits transfer from Colab). Do not use test data for tuning.
- **Licensing:** Ultralytics YOLOv8 (`8.4.262`) is licensed under **AGPL-3.0**; review [model_license.md](model_license.md) before distribution.
