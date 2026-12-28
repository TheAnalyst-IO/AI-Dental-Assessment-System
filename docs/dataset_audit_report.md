# Dataset Audit Report — Phase 6

**Audit Status:** `PENDING EXTERNAL / CLOUD EXECUTION`  
**Last Verified Environment Check:** `2026-12-22`  
**Dataset:** *Annotated intraoral image dataset for dental caries detection*  
**Official Source:** Zenodo Record `14827784` — [https://doi.org/10.5281/zenodo.14827784](https://doi.org/10.5281/zenodo.14827784)  
**Dataset License:** **`CC BY 4.0`** (Open Access) — *separate from the accompanying Scientific Data paper (`10.1038/s41597-025-05647-9`, `CC BY-NC-ND 4.0`).*

> **Honesty Statement:** No fabricated or copied dataset statistics appear in this report. Because the local workstation does **not** have sufficient free space to download and extract the `1.46 GiB` `Benchmarking Dataset.zip` archive safely, **no raw images have been extracted or counted locally yet**. Observed runtime values are marked `PENDING` until the prepared Colab notebook or external-drive command is executed.

---

## 1. Documentation & Script Reconciliation (Completed)

Reviewed `docs/research_review.md`, `docs/dataset_documentation.md`, `docs/ai_methodology.md`, `docs/dataset_audit_workflow.md`, `ai_model/preprocessing/inspect_dataset.py`, and `ai_model/datasets/verify_dataset.py`:

| Finding | Action Taken |
| --- | --- |
| Previous `inspect_dataset.py` lacked image-format counts, near-duplicate perceptual hashing (`dHash`), orphan-label detection, bbox clipping checks, COCO/Pascal/LabelMe content parsing, sample bbox visualizations, and charts | Upgraded [inspect_dataset.py](../ai_model/preprocessing/inspect_dataset.py) and added unit test [test_inspect_dataset.py](../ai_model/preprocessing/test_inspect_dataset.py) |
| Previous `dataset_audit_workflow.md` wrote JSON to `ai_model/research/dataset_audit_report.json`, differing from Phase 6 target `docs/dataset_audit_results.json` | Aligned docs, script flags, and Colab notebook to output `docs/dataset_audit_results.json`, `ai_model/research/sample_annotations/`, and `ai_model/research/charts/` |
| Previous `dataset_documentation.md` retained earlier `C: 5.12 GB` free-space snapshot | Updated with exact current reading (`C: 0.71 GB` free) |
| `verify_dataset.py` MD5/size constants match Zenodo API record `14827784` | Confirmed exact match (`1,569,536,122` bytes, MD5 `852520f16faf65f4704ee06bd82561fa`) |

---

## 2. Storage & Compute Decision

Measured live on this Windows workstation (`2026-12-22`):

| Resource | Measured Value | Implications |
| --- | --- | --- |
| Drive `C:` free | **`0.71 GB`** | **Unsafe for any large download** |
| Drive `D:` free | **`2.32 GB`** | Insufficient for `1.46 GiB` zip + extracted files (~3+ GiB) |
| Drive `E:` free | **`1.10 GB`** | Insufficient |
| External drive attached | **None detected** | Option A requires attaching an external drive (`≥ 10 GB` free recommended) |
| Python / PyTorch | `3.9.13` / **`2.8.0+cpu`** | CPU-only (`cuda_available: False`) |

### Selected Archive (Do NOT Download Both Unnecessarily)

- **Download only:** **`Benchmarking Dataset.zip`** (`1,569,536,122` bytes / `1,496.83 MiB`, MD5 `852520f16faf65f4704ee06bd82561fa`).
  - *Why:* Already contains the official `train/`, `valid/`, and `test/` splits alongside all four annotation formats (`yolo/`, `coco/`, `pascal/`, `labelme/`) and `images/`.
- **Skip for initial audit:** `Dataset.zip` (`1,503.10 MiB`) — contains raw view-grouped images without pre-split evaluation folders. Only needed later if performing stratified error analysis by camera view (`Frontal`, `Left_Lateral`, `Right_Lateral`, `Maxillary_Occlusal`, `Mandibular`) or retractor status.

### Recommended Execution Path

- **Option B (Recommended Now):** Open [phase6_colab_dataset_audit.ipynb](../ai_model/research/phase6_colab_dataset_audit.ipynb) in Google Colab, verify runtime disk/RAM/GPU with cell 1, download directly from Zenodo into `/content/`, run `inspect_dataset.py`, inspect inline annotated samples & charts, and download only the lightweight `phase6_audit_outputs.zip` back to this repository.
- **Option A (Alternative):** Attach an external drive with `≥ 10 GB` free and follow [dataset_audit_workflow.md](dataset_audit_workflow.md).

---

## 3. Observed Dataset Audit Summary (To Be Populated After Execution)

| Metric | Observed Value | Status |
| --- | --- | --- |
| Declared total images (Zenodo/paper metadata) | 6,313 | Metadata only |
| Actual total images counted | `null` | **PENDING** |
| Actual usable images (non-corrupt) | `null` | **PENDING** |
| Corrupted / unreadable images | `null` | **PENDING** |
| Official `train` / `valid` / `test` counts | `null` / `null` / `null` | **PENDING** |
| Image formats & top resolutions | `null` | **PENDING** |
| Class IDs & names (`d` vs `D` confirmed?) | `null` | **PENDING** |
| Bounding-box counts per class | `null` | **PENDING** |
| Missing / orphan / empty YOLO label files | `null` | **PENDING** |
| Invalid / clipped bounding boxes | `null` | **PENDING** |
| LabelMe `shape_type` (rectangle vs polygon) | `null` | **PENDING** |
| Exact duplicate groups (within / across splits) | `null` | **PENDING** |
| Near-duplicate cross-split pairs (`dHash`) | `null` | **PENDING** |
| Participant-level leakage verifiable? | `false` (pending metadata check) | **PENDING** |

Machine-readable record: [dataset_audit_results.json](dataset_audit_results.json).

---

## 4. Annotation Semantics & Verification Checklist

Expected semantics (from dataset documentation — **to be confirmed visually against real extracted samples**):

- **`d`** = primary tooth with visible decay (bounding box around suspected affected tooth)
- **`D`** = permanent tooth with visible decay (bounding box around suspected affected tooth)
- **Not present in labels:** disease severity (ICDAS stage), exact pixel-level lesion segmentation masks, FDI tooth numbering (11–48), or treatment requirements.

Checklist once `phase6_audit_outputs.zip` is downloaded from Colab:
1. Extract `dataset_audit_results.json` → `docs/dataset_audit_results.json`
2. Extract `sample_annotations/*.jpg` → `ai_model/research/sample_annotations/`
3. Extract `charts/*.png` → `ai_model/research/charts/`
4. Visually inspect all 8 sample images to confirm `d`/`D` boxes enclose affected teeth (not micro-lesion polygons) and check lighting/glare/blur quality.
5. Update this report and `docs/ai_model_selection.md` with observed counts before approving Phase 3 training.

---

## 5. Training Readiness Gate

**Training status:** **BLOCKED — NOT APPROVED YET**

Training must wait until:
1. Real `train` / `valid` / `test` counts, class balance (`d` vs `D`), and invalid/duplicate rates are measured and reviewed.
2. Any cross-split exact or near-duplicate leakage is documented (and resolved only with a documented scientific justification while preserving official splits wherever valid).
3. Participant-level leakage limitation is explicitly stated if no subject ID mapping exists in the archive.
4. Actual Colab/GPU compute allocation (`nvidia-smi`, VRAM, session limits) is recorded.
