# Limitations and Risks

**Last Updated:** 2026-12-22

---

## 1. Clinical & Safety Limitations

- **Academic prototype only:** Not a medical device, not cleared/approved by any regulatory authority (e.g., FDA, CE, CDSCO), and must not be used for clinical diagnosis, treatment prescription, or triage of real patients.
- **No autonomous diagnosis:** Visual RGB photographs alone cannot detect sub-surface/interproximal caries reliably, assess lesion depth into dentin/pulp, or evaluate radiographic periapical status. Qualified dentists combine visual-tactile exams (often after air drying) with radiographs and patient history.
- **No prescriptions or dosages:** Treatment-planning support provides general educational information only and explicitly excludes medication names/dosages or definitive treatment directives.
- **Simulated virtual cases:** Module 2 demonstration cases are synthetic educational representations, not real patient records or clinical evidence.

---

## 2. Dataset & Research Limitations

- **Age demographic scope:** The candidate dataset (*Annotated intraoral image dataset for dental caries detection*, Ahmed et al., 2025) focuses on individuals aged **10 to 24 years** (mixed and permanent dentitions). Generalization to young children with predominantly primary dentition or older adults with extensive restorations, crowns, root caries, or tooth wear is unproven and expected to degrade.
- **Geographic / device distribution:** Collected within a specific clinical/educational setting using smartphone cameras; performance on images from different camera sensors, flash setups, lighting environments, and populations may vary.
- **RGB photographic constraints:** Saliva specular reflections, plaque/calculus, shadows, motion blur, staining/fluorosis, and missing retractors can obscure lesions or trigger false positives.
- **Early non-cavitated lesions:** Consistent with published systematic reviews, detecting early enamel lesions (ICDAS 1–2) strictly from 2D photographs is significantly more difficult than detecting frank cavitation.
- **Uninspected local sample status:** At the end of Phase 1, the full ZIP archives (~3.0 GB combined) have **not yet been downloaded locally**, so exact class balance, annotation errors, duplicate rates, and image quality defects remain to be audited.
- **Paper vs. dataset license distinction:** The *Scientific Data* paper (`10.1038/s41597-025-05647-9`) carries a **CC BY-NC-ND 4.0** license, whereas the Zenodo dataset (`10.5281/zenodo.14827784`) carries **CC BY 4.0**. Reuse must respect each license separately (attribution required for the dataset; do not redistribute derivative copies of the paper itself).

---

## 3. Technical & Local Environment Limitations

- **Disk space constraint:** Local workstation currently reports `C:` **5.12 GB free**, `D:` **2.32 GB free**, and `E:` **1.10 GB free**. Downloading and extracting both Zenodo ZIP archives (`~3.0 GB` compressed + `~3.0 GB` extracted) exceeds available space on any single drive.
- **Compute constraint:** Environment currently has **CPU-only PyTorch (`2.8.0+cpu`)**. Full deep learning object detection training on 6,313 images will be impractically slow on CPU and should be run on a GPU environment (e.g., Google Colab / Kaggle / institutional GPU).
- **Python version:** Local interpreter is **Python 3.9.13** (near/at end-of-life upstream). Code should maintain strict 3.9 type-annotation compatibility (`from __future__ import annotations`, `typing.Optional`), and upgrading to Python 3.11+ is recommended for future deployments.
- **SQLite concurrency:** Suitable for single-user local academic development; multi-user deployment should switch `DATABASE_URL` to PostgreSQL.
- **No authentication / multi-tenancy in Phase 1–2:** Intended for local academic demonstration with fictional case IDs and zero personally identifiable information (PII). Authentication, role-based access control, audit logging, and TLS encryption would be required before any networked deployment.
