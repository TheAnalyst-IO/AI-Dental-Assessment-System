# Model & Framework Licensing Disclosure (Phase 8)

**Last Updated:** `2026-12-28`

---

## 1. Ultralytics YOLOv8 License (`AGPL-3.0`)

The Phase 7 baseline model (`baseline_yolov8s_best.pt`) was trained using **Ultralytics YOLOv8 (`ultralytics 8.4.262`)**.

- **License:** **GNU Affero General Public License v3.0 (`AGPL-3.0`)** or a separate commercial **Ultralytics Enterprise License** (no Enterprise license has been purchased for this project).
- **Important obligation:** Because `ultralytics` is licensed under **AGPL-3.0**, this application is **not** free of AGPL-3.0 obligations if distributed or offered as a network service incorporating Ultralytics code/weights.
- **Before any redistribution or deployment outside permitted academic/license-compliant use:** Review AGPL-3.0 source-disclosure obligations (or evaluate migrating to a permissively licensed detector such as `torchvision` Faster R-CNN under `BSD-3-Clause`).

---

## 2. Dataset & Paper Licenses (Distinct — Do Not Conflate)

- **Dataset:** *Annotated intraoral image dataset for dental caries detection* (Zenodo Record `14827784`, DOI: `https://doi.org/10.5281/zenodo.14827784`) — **`CC BY 4.0`** (Open Access; requires attribution).
- **Accompanying Paper:** Ahmed et al. (2025), *Scientific Data*, 12(1), Article 1297 (DOI: `https://doi.org/10.1038/s41597-025-05647-9`) — **`CC BY-NC-ND 4.0`** (do not redistribute derivative copies of the paper itself).

---

## 3. Weight Distribution Notice

Trained model weights (`*.pt`) are **gitignored** and excluded from public static frontend serving. They are stored solely in `ai_model/models/` for authorized local academic execution.
