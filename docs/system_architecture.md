# System Architecture

**Project:** AI-Assisted Dental Image Assessment and Virtual Treatment Planning System  
**Architecture Style:** Decoupled modular monolith (SPA frontend + REST API backend + offline ML pipeline)  
**Last Updated:** 2026-12-22

---

## 1. High-Level Architecture

```mermaid
flowchart LR
    User["User (Student / Researcher / Reviewer)"]
    FE["Frontend SPA\nReact + TypeScript + Vite\nTailwind + Recharts"]
    API["Backend API\nFastAPI + Pydantic v2\n/api/v1"]
    SVC["Application Services\nUpload Validation\nAssessment Adapter\nCase & Note Services\nReport Service (planned)"]
    DB[("Relational Database\nSQLite (local dev)\nPostgreSQL-compatible")]
    FS[("Private File Storage\nstorage/uploads/\nstorage/reports/")]
    AI["AI Inference Module\nai_model/inference/\n(Model Not Yet Available)"]
    TRAIN["Offline ML Pipeline\nai_model/datasets/\npreprocessing/ training/ evaluation/"]

    User --> FE
    FE -->|"REST JSON / Multipart"| API
    API --> SVC
    SVC --> DB
    SVC --> FS
    SVC --> AI
    TRAIN -->|"Validated weights +\neval metrics JSON"| AI
```

---

## 2. Separation of Responsibilities

| Layer | Location | Responsibility |
| --- | --- | --- |
| **Presentation** | `frontend/` | Navigation, dashboard visualizations, image upload UI, interactive 2D dental arch, treatment-education views, case history, report download trigger. No direct filesystem or database access. |
| **API & Validation** | `backend/app/api/`, `backend/app/schemas/` | Versioned HTTP endpoints (`/api/v1`), Pydantic v2 input/output validation, structured error responses, CORS enforcement. |
| **Business Services** | `backend/app/services/` | Secure image upload validation (extension, MIME, Pillow verification, size limit, UUID storage naming), assessment orchestration, explicit `model_unavailable` fallback, virtual/treatment seed lookup. |
| **Persistence** | `backend/app/models/`, `backend/app/database/`, `backend/alembic/` | SQLAlchemy 2.x relational schema portable across SQLite and PostgreSQL, Alembic migrations. |
| **Private Media Storage** | `storage/uploads/`, `storage/reports/` | Stored strictly **outside** `frontend/public/` and never exposed as an unvalidated static directory. Served safely via API endpoints with path-resolution checks. |
| **AI Pipeline (Offline + Inference)** | `ai_model/` | Dataset download/verification, inspection, preprocessing, training, evaluation, and model loading adapter. Decoupled so the backend operates cleanly before a model is trained. |

---

## 3. Relational Database Schema

Designed for SQLite in local development and PostgreSQL in deployment (standard SQLAlchemy types, explicit foreign keys, UTC timestamps, UUID/string public identifiers, JSON columns compatible with both engines).

```mermaid
erDiagram
    CASES ||--o{ UPLOADED_IMAGES : contains
    CASES ||--o{ ASSESSMENTS : has
    CASES ||--o{ CASE_NOTES : records
    CASES ||--o{ GENERATED_REPORTS : exports
    UPLOADED_IMAGES ||--o{ ASSESSMENTS : evaluated_in
    MODEL_VERSIONS ||--o{ ASSESSMENTS : produced_by
    VIRTUAL_DENTAL_CASES ||--o{ CASES : referenced_by

    CASES {
        int id PK
        string case_reference UK "Fictional academic ID (e.g. CASE-2026-XXXX)"
        string title
        string description
        string status "draft | assessed | reviewed | archived"
        int virtual_case_id FK "nullable"
        datetime created_at
        datetime updated_at
    }
    UPLOADED_IMAGES {
        int id PK
        int case_id FK "nullable until attached"
        string stored_filename UK "UUID-based filename"
        string original_filename "Sanitized display name"
        string content_type
        int file_size_bytes
        int width_px
        int height_px
        string sha256_checksum
        string relative_storage_path
        datetime uploaded_at
    }
    MODEL_VERSIONS {
        int id PK
        string name
        string version UK
        string task_type "object_detection | segmentation | classification"
        string architecture
        string dataset_source
        string weights_path
        boolean is_active
        json evaluation_metrics "NULL unless verified real evaluation"
        datetime created_at
    }
    ASSESSMENTS {
        int id PK
        int case_id FK "nullable"
        int image_id FK
        int model_version_id FK "nullable when model unavailable"
        string status "model_unavailable | pending | completed | failed"
        string summary
        float confidence_threshold
        json predictions "NULL when model_unavailable"
        string annotated_image_path "nullable"
        string disclaimer
        datetime created_at
    }
    VIRTUAL_DENTAL_CASES {
        int id PK
        string code UK
        string title
        string condition_category "healthy | early_caries | moderate_caries | advanced_caries"
        string tooth_code "FDI notation (e.g. 36)"
        string affected_surface
        string severity_label
        string educational_summary
        boolean is_simulated "Always true for demo cases"
        json tooth_highlights
        string reference_source
        datetime created_at
    }
    TREATMENT_INFORMATION {
        int id PK
        string condition_key UK
        string title
        string overview
        json general_care_options
        json professional_pathway
        json prevention_tips
        string source_name
        string source_url
        string safety_disclaimer
        datetime updated_at
    }
    CASE_NOTES {
        int id PK
        int case_id FK
        string author_label "Non-PII academic label"
        string note_text
        datetime created_at
        datetime updated_at
    }
    GENERATED_REPORTS {
        int id PK
        int case_id FK
        int assessment_id FK "nullable"
        string report_filename UK
        string relative_storage_path
        int file_size_bytes
        boolean includes_ai_predictions
        datetime generated_at
    }
```

### Privacy & Academic Safety Design

- **No PII stored:** Cases use fictional reference codes (`CASE-YYYY-XXXXXXXX`) without patient names, birthdates, phone numbers, or national identifiers.
- **No fabricated AI results:** When no active trained `ModelVersion` exists, `POST /api/v1/assessments` stores an assessment with `status="model_unavailable"` and `predictions=null`, returning a clear message explaining that real inference is not yet configured.
- **Non-diagnostic terminology:** Every assessment response includes a clinical disclaimer stating findings require review by a qualified dentist.

---

## 4. Security & Upload Hardening

1. **Extension allowlist:** Only `.jpg`, `.jpeg`, `.png`, `.webp`.
2. **MIME type allowlist:** `image/jpeg`, `image/png`, `image/webp`.
3. **File size limit:** Enforced server-side using `MAX_UPLOAD_SIZE_MB` (default `10 MB`).
4. **Content inspection:** Image bytes are decoded and verified with Pillow (`Image.open` + `verify()` + reopen for dimensions) to reject disguised non-image payloads or corrupted files.
5. **Safe filenames & paths:** Original filename is stripped of path components and stored only as display metadata; the file on disk receives a generated `uuid4` filename. Every file access checks `resolved_path.is_relative_to(storage_root)` (implemented with Python 3.9-safe path containment check).
6. **External storage location:** Uploads live in `storage/uploads/`, outside `frontend/public/` and `frontend/dist/`.

---

## 5. Planned & Implemented REST API Surface (`/api/v1`)

| Method | Endpoint | Purpose | Phase Status |
| --- | --- | --- | --- |
| `GET` | `/api/v1/health` | Service health & database connectivity check | Phase 2 |
| `GET` | `/api/v1/models/status` | AI model availability, active version, real eval metrics | Phase 2 |
| `GET` | `/api/v1/dashboard/summary` | Real aggregate counts from DB (zero fabricated stats) | Phase 2 |
| `GET` | `/api/v1/cases` | List/search/filter saved cases | Phase 2 |
| `POST` | `/api/v1/cases` | Create a new academic case | Phase 2 |
| `GET` | `/api/v1/cases/{case_id}` | Get full case details (images, assessments, notes) | Phase 2 |
| `PATCH` | `/api/v1/cases/{case_id}` | Update case metadata/status | Phase 2 |
| `DELETE` | `/api/v1/cases/{case_id}` | Delete case & related records | Phase 2 |
| `POST` | `/api/v1/cases/{case_id}/notes` | Add note to a case | Phase 2 |
| `DELETE` | `/api/v1/cases/{case_id}/notes/{note_id}` | Delete a note | Phase 2 |
| `POST` | `/api/v1/images/upload` | Validate & upload intraoral image | Phase 2 |
| `GET` | `/api/v1/images/{image_id}/content` | Safely stream stored image bytes | Phase 2 |
| `POST` | `/api/v1/assessments` | Run assessment (returns `model_unavailable` honestly until model exists) | Phase 2 |
| `GET` | `/api/v1/assessments` | List assessments | Phase 2 |
| `GET` | `/api/v1/assessments/{assessment_id}` | Get single assessment | Phase 2 |
| `GET` | `/api/v1/virtual-cases` | List clearly labeled simulated dental cases | Phase 2 |
| `GET` | `/api/v1/treatment-info` | List sourced educational treatment-planning pathways | Phase 2 |
| `POST` | `/api/v1/reports` | Generate PDF report via ReportLab | Planned (Phase 4/5) |
| `GET` | `/api/v1/reports/{report_id}/download` | Download generated PDF | Planned (Phase 4/5) |
