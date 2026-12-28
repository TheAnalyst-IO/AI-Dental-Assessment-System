# Model Limitations (Phase 8)

**Last Updated:** `2026-12-28`

---

## 1. Scope & Clinical Limitations

- **Research prototype only:** Not a regulatory-cleared medical device and must not be used for diagnosis, screening decisions, or treatment prescriptions.
- **Class meaning constraint:** `0 = D` (permanent tooth with visible decay) and `1 = d` (primary tooth with visible decay) mark suspected affected-tooth bounding boxes only. They do **not** provide disease severity (ICDAS stage), exact cavity boundary segmentation, FDI tooth numbering, pulp status, or treatment plans.
- **Zero detections ≠ healthy:** An image with zero regions passing the confidence threshold must never be interpreted as a healthy mouth or proof that caries is absent. Sub-surface, interproximal, and subtle early enamel lesions are frequently invisible in 2D RGB photographs.
- **Confidence scores:** Model confidence reflects similarity to annotated training examples, not a calibrated probability of disease.

---

## 2. Observed Performance Disparity (Phase 7 Baseline)

- Class **`d`** (primary teeth: Precision `0.7157`, Recall `0.6667`, AP@0.5 `0.6994`) underperformed relative to Class **`D`** (permanent teeth: Precision `0.8424`, Recall `0.8695`, AP@0.5 `0.9137`), reflecting smaller representation or greater visual ambiguity in mixed-dentition photographs.
- Demographic and imaging bias: Trained on a specific cohort and smartphone camera setup; performance on other age groups, cameras, flash lighting, plaque, staining, restorations, or saliva glare is unverified.

---

## 3. Operational & Local Hardware Limitations

- Checkpoint `best.pt` is still stored in Google Drive (`MyDrive/AI-Dental-Assessment-System/Phase7/best.pt`) and has not yet been transferred locally.
- Local Windows environment is CPU-only (`torch 2.8.0+cpu`, `cuda: False`), so CPU inference will be substantially slower than Tesla T4 GPU inference.
- Single-user local academic deployment without authentication; must **not** be exposed publicly without auth, rate limiting, TLS, and security review.
