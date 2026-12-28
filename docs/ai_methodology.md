# AI Methodology

**Status:** Design & task selection based on verified dataset metadata; **no model has been trained or evaluated yet**.  
**Last Updated:** 2026-12-22

---

## 1. Honest Current State

- **Active trained model:** `None`
- **Inference status:** `model_unavailable`
- **Reported project metrics:** *None.* No accuracy, precision, recall, F1, or mAP values are claimed or fabricated for this application.

Until the Zenodo dataset (`10.5281/zenodo.14827784`) is downloaded, inspected locally, and used to train and evaluate a model on a genuine held-out test split, the backend explicitly returns `status="model_unavailable"` for assessment requests.

---

## 2. Dataset-Driven Task Selection

Rather than selecting a model architecture blindly, task selection follows the verified annotation format of the candidate public dataset:

| Evidence from Zenodo `14827784` | Implication |
| --- | --- |
| Task declared in Zenodo metadata: **Object detection** | Predict localized bounding boxes around suspected carious regions |
| Annotations provided in **YOLO (`.txt`), COCO (`.json`), Pascal VOC (`.xml`), and LabelMe (`.json`)** | Native support for object detection; LabelMe JSON contents must still be inspected after download to verify whether polygons or rectangles are stored |
| Dataset includes `Benchmarking Dataset/` with `train/`, `valid/`, and `test/` folders | Supports reproducible train/val/test evaluation once checked for duplicate/patient leakage |
| Full `Dataset/` also organizes images by capture condition (`no_retractors`, `pilot`, `retractors`) and 5 intraoral views (`Frontal`, `Left_Lateral`, `Mandibular`, `Maxillary_Occlusal`, `Right_Lateral`) | Enables stratified error analysis by camera view and retractor presence |

### Selected Primary AI Task

**Object Detection** — detecting and localizing suspected dental caries regions using bounding boxes on intraoral RGB photographs.

- **Not selected (initial version):**
  - *Image-level classification alone* — loses spatial localization needed for educational review and visual overlays.
  - *Pixel-level semantic segmentation* — not assumed unless post-download inspection of `Labelme/` confirms accurate polygon masks.
  - *Full tooth numbering (FDI 11–48)* — excluded from the initial model scope unless verified tooth-ID annotations exist in the downloaded dataset.

---

## 3. Candidate Model Comparison Plan

Once the dataset is downloaded and audited, the following object detection families are recommended for controlled comparison (all runnable under PyTorch):

| Model Family | Strengths | Trade-offs | Fit for This Project |
| --- | --- | --- | --- |
| **YOLOv8s** (single-stage anchor-free) | Strong accuracy-to-speed balance; native YOLO `.txt` support; fast inference on CPU for single images | Requires `ultralytics` dependency (note AGPL-3.0 vs. academic use check) | **Primary candidate** (also enables direct comparison to the base paper's reported benchmark) |
| **YOLOv5s** (single-stage anchor-based) | Mature, lightweight, low VRAM requirement | Older architecture; lower ceiling on small lesions | Baseline comparison |
| **Faster R-CNN (ResNet-50-FPN / MobileNetV3-FPN)** (two-stage, `torchvision`) | Built directly into PyTorch/`torchvision` (BSD-3-Clause); strong localization on small objects | Slower CPU inference; requires COCO/VOC loader | **Strong permissively licensed baseline** |
| **SSD-MobileNet-v2 / SSDLite** | Very small footprint for edge/mobile | Lower recall on small or overlapping caries | Lightweight efficiency benchmark |

> **Hardware Note:** The current local machine has **Python 3.9.13**, **PyTorch `2.8.0+cpu`** (CPU-only), and **5.12 GB free on `C:`**. Model training should be executed on a GPU-enabled environment (e.g., Google Colab / Kaggle / institutional GPU) or after freeing storage, while CPU inference of a compact exported model can run locally.

---

## 4. Planned Preprocessing & Leakage Prevention

Before training any model:

1. **Checksum verification:** Validate MD5 checksums of downloaded Zenodo archives against Zenodo metadata.
2. **Dataset audit script (`ai_model/preprocessing/`):** Count total images, corrupted files, image dimensions, bounding-box counts per class, empty-label images, and bounding-box area distribution.
3. **Leakage checks:**
   - Compute perceptual hashes / SHA-256 hashes across `train/`, `valid/`, and `test/` in `Benchmarking Dataset/` to verify no exact or near-duplicate images cross splits.
   - Check filename patterns for subject/patient IDs to prevent same-patient leakage if metadata permits.
   - Document any split adjustments transparently.
4. **Preprocessing:** Standardize color space (RGB), letterbox/resize to model input resolution (e.g., `640x640`), normalize per model convention, and apply realistic dental augmentations *only on the training set* (mild brightness/contrast jitter for lighting variation, small affine rotation/scaling, horizontal flip only after verifying label semantics).
5. **Class imbalance handling:** Measure actual class counts first (e.g., primary vs. permanent caries if both classes appear), then decide whether to use stratified sampling, focal/weighted loss, or single-class merging — documented with rationale.

---

## 5. Planned Evaluation Metrics (Held-Out Test Set)

For object detection:
- **mAP@0.5** (primary localization & detection metric)
- **mAP@0.5:0.95** (stricter IoU localization metric)
- **Precision** (positive predictive quality; reducing false positives)
- **Recall / Sensitivity** (avoiding missed suspected carious regions)
- **F1-score** (harmonic mean across confidence thresholds, with PR curve)
- **Per-view & per-condition breakdown** (retractors vs. no retractors; frontal vs. occlusal vs. lateral), if metadata mapping is available in the downloaded archive
- **Inference latency (ms/image)** measured honestly on local CPU

---

## 6. Interpretability & Safety Presentation

- Display bounding boxes overlaid on the original uploaded image with confidence scores and threshold controls.
- Use non-diagnostic terminology in UI and PDF reports: *"AI-detected region for further review"* — never *"Confirmed cavity"* or *"Diagnosis"*.
- Include model version, dataset source, evaluation date, and known limitations in every generated report.
- Never show synthetic/placeholder bounding boxes when the model is unavailable.
