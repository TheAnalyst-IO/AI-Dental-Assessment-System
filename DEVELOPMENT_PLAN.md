# Development Plan

**Project:** AI-Assisted Dental Image Assessment and Virtual Treatment Planning System  
**Type:** Academic & educational decision-support prototype (not a clinical diagnostic device)  
**Last Updated:** 2026-12-22

---

## Status Legend

- `[x]` Completed and verified
- `[~]` In progress / partially completed (see notes)
- `[ ]` Not started
- `[!]` Blocked / requires external resource or user decision

---

## Phase 1 — Research and Project Foundation

- [x] Inspect empty workspace (`c:\AI-Dental-Assessment-System`) and installed tool versions (Python 3.9.13, Node.js v24.15.0, npm 11.12.1, git 2.54.0.windows.1)
- [x] Check system storage & compute constraints (`C:` ~4.3 GB free after frontend/backend installs; `D:` 2.32 GB, `E:` 1.10 GB; PyTorch `2.8.0+cpu`)
- [x] Research and verify peer-reviewed dental caries detection papers via CrossRef & publisher metadata
- [x] Verify candidate base paper: *Annotated intraoral image dataset for dental caries detection* (`10.1038/s41597-025-05647-9`, *Scientific Data*, 2025-07-25)
- [x] Verify Zenodo dataset metadata, DOI (`10.5281/zenodo.14827784`), CC BY 4.0 license, file sizes, MD5 checksums, and directory layout (`Data tree.txt`)
- [x] Document verified dataset label semantics (`d` = primary tooth with visible decay, `D` = permanent tooth with visible decay; no severity/segmentation/FDI/treatment labels)
- [x] Document verified clinical educational references (WHO, ADA, CDC, ICDAS)
- [x] Create `README.md`, `DEVELOPMENT_PLAN.md`, `docs/research_review.md`, `docs/dataset_documentation.md`, `docs/dataset_audit_workflow.md`, `docs/system_architecture.md`, `docs/ai_methodology.md`, and `docs/limitations.md`
- [x] Create project folder hierarchy (`frontend/`, `backend/`, `ai_model/`, `storage/`, `docs/`, `scripts/`)
- [x] Create `.gitignore`, `.env.example`, `backend/requirements.txt`, and `frontend/package.json`
- [!] Download Zenodo dataset archives (`Benchmarking Dataset.zip` 1.46 GiB / `Dataset.zip` 1.47 GiB) — **kept off local system drive (`C:`)**; use external drive or cloud GPU notebook per `docs/dataset_audit_workflow.md`
- [ ] Run `ai_model/preprocessing/inspect_dataset.py` on extracted dataset to audit counts, labels, boxes, duplicates, and leakage
- [ ] Finalize model selection after dataset audit is reviewed

---

## Phase 2 — Backend and Database

- [x] Create FastAPI application entrypoint, settings management, and CORS configuration
- [x] Configure SQLAlchemy engine/session with SQLite local default & PostgreSQL compatibility
- [x] Define relational ORM models (`Case`, `UploadedImage`, `Assessment`, `ModelVersion`, `VirtualDentalCase`, `TreatmentInformation`, `CaseNote`, `GeneratedReport`)
- [x] Define Pydantic v2 request/response schemas
- [x] Configure Alembic migration scaffolding and verified initial migration (`1a0c752905fa_initial_schema.py`)
- [x] Implement health, AI model status, and live dashboard summary endpoints (`/api/v1/health`, `/api/v1/models/status`, `/api/v1/dashboard/summary`)
- [x] Implement case-management CRUD endpoints (create, list, search/filter, get, update, delete)
- [x] Implement safe image-upload API (extension, MIME, Pillow integrity verification, size limit, UUID filenames, path-traversal protection, storage outside `frontend/`)
- [x] Implement assessment API with honest `model_unavailable` state (no fabricated predictions)
- [x] Implement virtual dental cases and educational treatment-information seed/read APIs
- [x] Implement case notes endpoints
- [x] Implement PDF report generation, metadata, listing, and safe download APIs using ReportLab (`POST /api/v1/reports`, `GET /api/v1/reports`, `GET /api/v1/reports/{id}`, `GET /api/v1/reports/{id}/download`)
- [x] Implement backend unit/integration tests with Pytest (`9 passed`)

---

## Phase 3 — AI Model Development

- [x] Prepare standalone offline dataset audit script (`ai_model/preprocessing/inspect_dataset.py`) and workflow guide (`docs/dataset_audit_workflow.md`)
- [!] Acquire verified dataset onto external storage or cloud GPU notebook (Colab/Kaggle)
- [ ] Execute dataset audit and review class balance, box validity, duplicates, and participant-level leakage
- [ ] Implement preprocessing pipeline & augmentation strategy
- [ ] Train baseline object detection models (e.g., YOLOv8s and/or Torchvision Faster R-CNN)
- [ ] Evaluate on held-out `test/` split (Precision, Recall, F1, mAP@0.5, mAP@0.5:0.95)
- [ ] Save model weights, configuration, checksums, and evaluation JSON to `ai_model/models/`
- [ ] Implement real inference wrapper in `ai_model/inference/`
- [ ] Register trained `ModelVersion` in database and connect to backend assessment service
- [ ] Document empirical results and model limitations in `docs/ai_methodology.md` and `docs/limitations.md`

---

## Phase 4 — Frontend Development

- [x] Install frontend packages (`npm install` inside `frontend/`)
- [x] Build shared layout, responsive sidebar/mobile drawer, light healthcare theme tokens
- [x] Build Dashboard page (live API metrics, Recharts chart of real counts, honest empty states, AI availability banner)
- [x] Build Dental Image Assessment page (upload, client validation, preview, XHR progress, assessment run, honest `model_unavailable` state, real bbox overlay slot, save to case)
- [x] Build Interactive 2D Virtual Dental Simulation (selectable 32-tooth SVG arch, anatomy inspector, sample educational cases with clear "Simulated" labels)
- [x] Build Treatment Planning page (sourced educational pathways, verified WHO/ADA/CDC links, non-prescriptive wording, case note submission)
- [x] Build Case History & Case Detail pages (create, search, status filter, view images/assessments, notes CRUD, delete, PDF generation/download)
- [x] Build Reports page (list, generate, download PDF reports)
- [x] Build Research & Dataset Information page (verified papers, Zenodo metadata, `d`/`D` label scope & limitations, checksums)
- [x] Build Settings page (live backend health, DB status, AI registry diagnostics)
- [x] Add Vitest + React Testing Library tests (`7 passed` with `ResizeObserver` jsdom stub)

---

## Phase 5 — Integration and Testing

- [x] Backend invalid upload & path traversal security tests
- [x] Database migration upgrade/downgrade verification
- [x] PDF report generation & valid binary download test (verified text contents with `pypdf` and visual page rendering)
- [x] Live full-stack Playwright E2E workflow tests (`scripts/e2e_verify.py` — Workflows A, B, C, D, E, security checks, desktop + mobile viewports, screenshot visual inspection & UI defect fixes)
- [ ] Real model inference integration test (blocked on external/cloud dataset audit & training)

---

## Phase 6 — Real Dataset Audit, Model Research & Final Verification

- [x] Review all research docs and audit scripts for consistency; reconcile output paths (`docs/dataset_audit_results.json`)
- [x] Re-check workstation storage & compute (`C:` `0.71 GB`, `D:` `2.32 GB`, `E:` `1.10 GB`, no external drive, PyTorch `2.8.0+cpu` CPU-only)
- [x] Upgrade `ai_model/preprocessing/inspect_dataset.py` (image formats, YOLO/COCO/Pascal/LabelMe parsing, box clipping, orphan labels, SHA-256 & `dHash` near-duplicates, sample bbox grid, distribution charts) and verify with `test_inspect_dataset.py`
- [x] Create Google Colab audit notebook (`ai_model/research/phase6_colab_dataset_audit.ipynb`) targeting **only** `Benchmarking Dataset.zip` (`1.46 GiB`, MD5 verified)
- [x] Create honest pending-audit deliverables (`docs/dataset_audit_report.md`, `docs/dataset_audit_results.json`, `docs/ai_model_selection.md`, `ai_model/research/sample_annotations/README.md`)
- [!] Execute real dataset audit inside Google Colab or on an external drive (`≥ 10 GB` free) and inspect genuine annotated sample images before approving training
- [ ] Populate `docs/dataset_audit_report.md`, `docs/dataset_audit_results.json`, and `ai_model/research/sample_annotations/` with observed results from Colab/external run
- [ ] Finalize training checkpoint decision after audit review (Phase 3 training remains paused)

---

## Phase 8 — YOLOv8s Model Integration

- [x] Record verified Phase 7 YOLOv8s baseline metrics unmodified (`mAP@0.5: 0.8066`, `D AP@0.5: 0.9137`, `d AP@0.5: 0.6994`; 69 epochs, best epoch 49, imgsz 640, seed 42, Tesla T4)
- [x] Implement thread-safe singleton inference & annotation service (`backend/app/services/model_service.py`) with startup loading, CUDA/CPU detection, RAM reporting, strict `{0: 'D', 1: 'd'}` class validation, and `model_unavailable` fallback
- [x] Add env configuration (`DENTAL_MODEL_PATH`, `DENTAL_MODEL_DEVICE`, `DENTAL_MODEL_CONFIDENCE`, `DENTAL_MODEL_IOU`, optional per-class overrides)
- [x] Extend APIs (`GET /api/v1/models/status`, `GET /api/v1/models/metrics`, `POST /api/v1/assessments`, `GET /api/v1/assessments/{id}/visualization`)
- [x] Integrate existing React AssessmentPage (read-only server threshold, side-by-side original & annotated images, D/d counts, zero-detection non-healthy wording, PDF trigger, exact Phase 8 disclaimer)
- [x] Extend ReportLab PDF report service with annotated prediction image, D/d table, device/threshold/latency, Phase 7 reference, and exact Phase 8 disclaimer
- [x] Add mocked backend (`backend/tests/test_model_integration.py`) and frontend integration tests
- [x] Create Phase 8 docs (`model_integration_report.md`, `inference_api_documentation.md`, `model_threshold_report.md`, `model_limitations.md`, `model_license.md`) and `ai_model/models/verify_checkpoint.py`
- [x] Transfer real checkpoint (`baseline_yolov8s_best.pt`, `22,522,858` bytes, SHA-256 `8d41fd991c51af1cea18afa60a6cb6a0ab717d1e509ccca66fe3b20be4280086`, verified `{0: 'D', 1: 'd'}`) and install `torchvision==0.23.0` + `ultralytics==8.4.262` (`--no-cache-dir --no-deps`, `C:` `0.54 GB` free)
- [x] Fix FastAPI CPU oneDNN/MKLDNN worker-thread crash (`mkldnn.enabled = False`) and `AssessmentRead` nested derived flags (`@model_validator`)
- [x] Complete live unmocked checkpoint-to-React-to-PDF Playwright E2E check (`scripts/e2e_real_model_verify.py`), CPU latency benchmark (`429.2 ms` avg on `mkldnn=False`), and full regression suite
- [ ] **Phase 8.2 — Genuine dental image validation:** transfer `phase8_real_dental_samples.zip` from Colab (`scripts/package_phase8_real_samples.py`) → run `scripts/run_phase8_2_validation.py` to record real `D`, `d`, and `D+d` predictions vs. ground-truth IoU matches (pending sample transfer; `clean_dataset/valid/` is not local)
- [x] **Phase 8.3 — PDF report verification:** `4/4` scenario tests passed (`D_only`, `d_only`, `D_and_d`, `zero_detections`) in `backend/tests/test_pdf_phase8_3.py`; Phase 8.6.1 removed unsupported `"Possible Early-Stage Decay"` / treatment-planning section (`docs/pdf_verification_report.md`)
- [~] **Phase 8.4 — Validation-only threshold analysis:** preserved decision keeping production threshold at **`0.25`** based on reported 201-image validation evidence (`0.25`: F1 `0.8632`, `20` misses vs `0.65`: F1 `0.8934`, `69` misses); sweep script ready at `scripts/analyze_validation_thresholds.py` (`docs/model_threshold_report.md`)
- [x] **Phase 8.5 — Complete regression testing:** baseline & post-fix backend `19/19 passed`, TypeScript `0 errors`, Vitest `9/9 passed`, Vite `npm run build` exited `0`
- [x] **Phase 8.6 — Documentation & UI cleanup:** fixed `Class d (Prim.)` capitalization bug, dynamic assessment helper text, updated `ResearchPage.tsx` (trained `baseline_phase7`, test vs. validation kept separate), `DashboardPage.tsx`, `SettingsPage.tsx`, `ReportsPage.tsx`, `verifiedResearch.ts`, `README.md`, and model docs
- [~] **Phase 9 — Final system validation:** checkpoint SHA-256 & `{0: 'D', 1: 'd'}` verified, live unmocked Playwright E2E + PDF (`0` forbidden phrases) passed (`E:\dental_tmp\phase9_e2e\`). Genuine `clean_dataset/valid/` photo check pending `phase8_real_dental_samples.zip` transfer. Full report: [docs/PHASE_8_5_TO_PHASE_9_COMPLETION_REPORT.md](docs/PHASE_8_5_TO_PHASE_9_COMPLETION_REPORT.md)
