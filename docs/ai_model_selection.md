# AI Model Selection & Comparison (Phase 6 Research)

**Status:** Preliminary literature- and engineering-based comparison — **final selection and hyperparameter lock require completed Phase 6 dataset audit outputs**.  
**Task Confirmed by Metadata:** **Object Detection** (bounding boxes for `d` = suspected affected primary tooth, `D` = suspected affected permanent tooth).  
**Last Updated:** `2026-12-22`

> **No model has been trained or evaluated in this repository yet.** Backend AI status remains `model_unavailable`.

---

## 1. Candidate Model Comparison

| Criterion | **YOLOv8s** (`ultralytics`) | **Faster R-CNN ResNet-50-FPN v2** (`torchvision`) | **SSDLite320-MobileNetV3-Large** (`torchvision`) |
| --- | --- | --- | --- |
| **Detector family** | Single-stage, anchor-free CNN | Two-stage region-proposal CNN (FPN) | Single-stage lightweight mobile CNN |
| **Annotation format compatibility** | Native YOLO `.txt` (`train/valid/test`) | Native COCO `.json` / custom PyTorch dataset loader | Native COCO `.json` / custom PyTorch dataset loader |
| **Relative training complexity** | Low (clean CLI/API, built-in augmentations & mAP logging) | Moderate (custom train loop, AMP, scheduler, COCO evaluator) | Moderate (custom loop, small 320px input limits small-object detail) |
| **Approximate model weight size** | ~22 MB (`.pt`, FP32/FP16 compact) | ~160–170 MB (`.pth`, heavier for local disk) | ~14 MB (`.pth`, smallest footprint) |
| **CPU inference suitability (local Windows)** | **Good** (fast single-image inference; ONNX export friendly) | **Slow** on CPU-only PyTorch (~1–3+ s/image typical) | **Very good** (lightweight mobile backbone) |
| **Small / overlapping tooth-box recall** | Strong at `640×640` | Very strong on small dense boxes | Lower recall at `320×320` on posterior teeth |
| **Academic reproducibility & paper parity** | **High** — directly comparable to base paper benchmark (Ahmed et al., 2025) | High — classic two-stage academic baseline | Moderate — useful as lightweight efficiency comparison |
| **Software license compatibility** | **AGPL-3.0** (`ultralytics`) — acceptable for open academic research; check licensing if ever commercialized | **BSD-3-Clause** (`torchvision`) — very permissive | **BSD-3-Clause** (`torchvision`) — very permissive |

---

## 2. Compute & Storage Reality

- **Local workstation:** Windows, Python `3.9.13`, PyTorch **`2.8.0+cpu`** (no CUDA GPU), **`C:` `0.71 GB` free**.
  - **Training locally is infeasible** due to both disk space and CPU-only compute.
  - **Single-image CPU inference** of a compact trained checkpoint (~15–25 MB) is practical locally once trained externally (provided small disk space is cleared or stored on `D:` / external drive).
- **Training environment:** Google Colab GPU runtime (verify actual GPU model, e.g., T4 15–16 GB VRAM, via `nvidia-smi` inside notebook before starting).

---

## 3. Preliminary Model-Selection Recommendation (Subject to Post-Audit Confirmation)

1. **Primary model candidate:** **YOLOv8s** (at `imgsz=640`)
   - Best fit for native YOLO `.txt` splits, strong single-stage precision/recall balance on affected-tooth bounding boxes, compact checkpoint size for local Windows CPU inference, and direct comparability to the base dataset paper.
   - *License note:* Explicitly disclose `AGPL-3.0` (`ultralytics`) in academic documentation.
2. **Baseline / comparison candidate (if GPU quota permits):** **Faster R-CNN (ResNet-50-FPN v2 or MobileNetV3-FPN)** from `torchvision`
   - Permissively licensed (`BSD-3-Clause`) two-stage baseline allowing an honest single-stage vs. two-stage comparison (and providing a permissive fallback if needed).
3. **Lightweight detector option:** **SSDLite320-MobileNetV3-Large** (optional efficiency check only if GPU time allows; lower priority because `320×320` resolution degrades fine intraoral visibility).

> Do **not** train all three models automatically. After reviewing the real audit outputs (class balance `d` vs `D`, image resolution, duplicate cleanup), start with **one well-controlled YOLOv8s run**, verify full test-set metrics and error examples, and add a Faster R-CNN baseline only if Colab GPU budget permits.

---

## 4. Proposed Starting Hyperparameters (Post-Audit Template — Do Not Run Yet)

*Finalize batch size, class weighting, and image resolution only after reviewing `docs/dataset_audit_results.json`.*

- **YOLOv8s initial configuration:**
  - `model`: `yolov8s.pt` (COCO-pretrained transfer learning)
  - `imgsz`: `640` (adjust if audited median aspect ratio/resolution suggests otherwise)
  - `epochs`: `50` with early stopping (`patience=10`)
  - `batch`: `16` (verify against actual Colab GPU VRAM)
  - `optimizer`: `auto` or `AdamW` / `SGD` (record exact choice & random `seed=42`)
  - `augmentations`: mild brightness/contrast jitter (`hsv_v`), modest scale/translate; verify whether horizontal flip preserves label semantics (yes for `d`/`D`, since labels are dentition type, not left/right tooth number)
  - `evaluation`: report **Precision, Recall, F1, mAP@0.5, mAP@0.5:0.95** on the held-out official `test/` split per class (`d` and `D`) and overall, plus CPU inference latency (ms/image).

---

## 5. Required Conditions Before Starting Training

- [ ] `docs/dataset_audit_results.json` populated from real `Benchmarking Dataset.zip` execution.
- [ ] Real `d` vs `D` class counts reviewed (note any severe class imbalance if primary teeth `d` are rare in the 10–24 age cohort).
- [ ] Exact/near-duplicate leakage across splits quantified and handled transparently.
- [ ] Sample ground-truth bounding-box images visually confirmed in `ai_model/research/sample_annotations/`.
- [ ] Actual Colab GPU & disk specs recorded.
