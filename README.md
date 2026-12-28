# AI-Assisted Dental Image Assessment and Virtual Treatment Planning System

> **Professional Review Disclaimer:** This application is an academic research prototype for dental image assessment. AI predictions identify image regions resembling annotated dental examples. They do not constitute a confirmed diagnosis, disease severity assessment or treatment recommendation. All findings require independent review by a qualified dental professional.

---

## Overview

This integrated full-stack academic application combines four connected modules focused on **dental caries detection** from intraoral photographs:

1. **AI-Based Dental Image Assessment** — Upload, validate, preview, and analyse intraoral photographs with the trained **YOLOv8s (`baseline_phase7`)** object-detection model loaded once at FastAPI startup (`0 = D` permanent-tooth category, `1 = d` primary-tooth category). Displays side-by-side original and annotated prediction images, confidence scores, inference latency, and safe `model_unavailable` fallback if the checkpoint is absent.
2. **Virtual Dental Simulation** — Interactive 32-tooth 2D SVG dental arch explorer with anatomy info and clearly labelled *simulated/educational* cases.
3. **Treatment-Planning Support** — General, source-attributed educational care pathways from WHO, ADA, and CDC (zero prescriptions or autonomous clinical decisions), plus case notes.
4. **Case Management and PDF Reports** — Persistent SQLite (PostgreSQL-compatible) case history, search/filter, safe file storage outside `frontend/`, and ReportLab PDF reports embedding both original and annotated images, `D`/`d` counts, Phase 7 reference metrics, and disclaimers.

---

## Verified Model & Dataset Summary

- **Model:** `YOLOv8s` (`baseline_phase7`, Ultralytics `8.4.262`, **AGPL-3.0** — see [docs/model_license.md](docs/model_license.md))
- **Checkpoint:** `ai_model/models/baseline_yolov8s_best.pt` (`22,522,858` bytes, SHA-256 `8d41fd991c51af1cea18afa60a6cb6a0ab717d1e509ccca66fe3b20be4280086`, verified class map `{0: 'D', 1: 'd'}`)
- **Phase 7 Test Metrics (Tesla T4, 69 epochs, best epoch 49, imgsz 640, seed 42):**
  - Overall: Precision `0.7790`, Recall `0.7681`, mAP@0.5 `0.8066`, mAP@0.5:0.95 `0.6416`
  - Class `D` (Permanent): Precision `0.8424`, Recall `0.8695`, AP@0.5 `0.9137`, AP@0.5:0.95 `0.7223`
  - Class `d` (Primary): Precision `0.7157`, Recall `0.6667`, AP@0.5 `0.6994`, AP@0.5:0.95 `0.5608`
- **Dataset:** Zenodo Record `14827784` (`CC BY 4.0`, DOI: [10.5281/zenodo.14827784](https://doi.org/10.5281/zenodo.14827784)) — audited clean split: `2,141` images (`train: 1,716`, `valid: 201`, `test: 224`; `6,115` `D`, `551` `d`). Paper: [10.1038/s41597-025-05647-9](https://doi.org/10.1038/s41597-025-05647-9) (`CC BY-NC-ND 4.0`).

---

## Local Setup & Quick Start

```powershell
# 1. Copy environment template (optional; safe defaults included)
Copy-Item .env.example .env

# 2. Verify real checkpoint
python ai_model/models/verify_checkpoint.py

# 3. Terminal 1 — Backend API
cd backend
alembic upgrade head
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
# OpenAPI docs: http://127.0.0.1:8000/docs

# 4. Terminal 2 — Frontend SPA
cd frontend
npm run dev
# App URL: http://localhost:5173
```

---

## Verification Commands

```powershell
# Backend tests (API, security, mocked & PDF scenario verification)
cd backend; pytest -v

# Frontend TypeScript, Vitest & production build
cd frontend; npx tsc --noEmit; npm run test:run; npm run build
```

---

## Documentation

- [DEVELOPMENT_PLAN.md](DEVELOPMENT_PLAN.md)
- [docs/model_integration_report.md](docs/model_integration_report.md)
- [docs/inference_api_documentation.md](docs/inference_api_documentation.md)
- [docs/model_threshold_report.md](docs/model_threshold_report.md)
- [docs/model_limitations.md](docs/model_limitations.md)
- [docs/model_license.md](docs/model_license.md)
- [docs/pdf_verification_report.md](docs/pdf_verification_report.md)
- [docs/real_dental_image_validation.md](docs/real_dental_image_validation.md)
- [docs/final_system_validation.md](docs/final_system_validation.md)
