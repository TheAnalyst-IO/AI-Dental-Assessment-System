# Model Limitations (Phase 8.6)

**Last Updated:** `2026-12-28`

---

## 1. Explicit Non-Capabilities (Outside Model Scope)

This **academic research prototype** (`YOLOv8s`, `baseline_phase7`) detects image regions resembling annotated dental examples. It is **not** a clinically validated diagnostic product and does **NOT**:

- Confirm a dental diagnosis.
- Determine decay severity (e.g., ICDAS 0–6).
- Identify early-stage or advanced-stage decay.
- Measure exact cavity boundaries or perform pixel-level lesion segmentation.
- Determine lesion depth.
- Predict disease progression.
- Prescribe medication or dosages.
- Automatically recommend a treatment plan based on a prediction.

All AI findings require independent review by a qualified dental professional.

---

## 2. Class Semantics & Performance Disparity

- **Class mapping:** `0 = D` (permanent-tooth category), `1 = d` (primary-tooth category). Exact casing must be preserved everywhere.
- **Zero detections ≠ healthy:** An image with zero regions passing the `0.25` threshold does **not** indicate a healthy mouth or rule out dental caries.
- **Class disparity (Phase 7 held-out test split):** Class `d` (Precision `0.7157`, Recall `0.6667`, AP@0.5 `0.6994`) underperforms Class `D` (Precision `0.8424`, Recall `0.8695`, AP@0.5 `0.9137`).
- **Confidence scores:** Model confidence reflects similarity to annotated training examples, not a calibrated probability of disease.

---

## 3. Data, Generalization & Hardware Limitations

- Trained on a specific cohort (ages 10–24, mixed/permanent dentitions) and smartphone camera setup; performance on other demographics, lighting, glare, plaque, restorations, or camera sensors is unverified.
- Current Windows workstation is CPU-only (`torch 2.8.0+cpu`) with low free space on `C:` (`~0.46 GB` free); use `E:` (`~2.2 GB` free) for temporary outputs when needed.
- Single-user local academic deployment without authentication; must **not** be exposed publicly without auth, rate limiting, TLS, and security review.
