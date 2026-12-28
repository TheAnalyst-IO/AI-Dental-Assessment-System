# Dataset Documentation

**Verification Date:** 2026-12-22  
**Verification Method:** Queried directly via Zenodo REST API (`https://zenodo.org/api/records/14827784`) and downloaded `Data tree.txt` (4,133 bytes).  
**Local Archive Download Status:** **NOT YET DOWNLOADED** (blocked by local free disk space; see Section 6).

---

## 1. Selected Primary Dataset

- **Title:** Annotated intraoral image dataset for dental caries detection
- **Creators (Aga Khan University):**
  - Syed Muhammad Faizan Ahmed
  - Muhammad Huzaifa Ghori
  - Aamna Khalid
  - Ayesha Nooruddin
  - Niha Adnan
  - Abhishek Lal
  - Fahad Umer
- **Zenodo Record ID:** `14827784`
- **Dataset DOI:** [https://doi.org/10.5281/zenodo.14827784](https://doi.org/10.5281/zenodo.14827784)
- **Zenodo API Record (HTTP 200 verified):** [https://zenodo.org/api/records/14827784](https://zenodo.org/api/records/14827784)
- **Publication Date on Zenodo:** `2025-02-07`
- **Access Right:** `open` (Open Access, downloadable without registration)
- **Dataset License:** Creative Commons Attribution 4.0 International (**`cc-by-4.0`**)
  - *Required attribution:* Cite both the Zenodo dataset DOI (`10.5281/zenodo.14827784`) and the accompanying *Scientific Data* article (`10.1038/s41597-025-05647-9`).
  - *Important distinction:* The *Scientific Data* **paper** itself carries a `CC BY-NC-ND 4.0` license; the **dataset** on Zenodo carries `CC BY 4.0`. Respect each license separately.
- **Related Placeholder Record Note:** Zenodo record `14723443` (published `2025-01-20`, same title, `cc-by-4.0`) contains **0 files** when queried via API. Always use record **`14827784`** for downloads.

---

## 2. Hosted Files & Checksums (Verified from Zenodo API)

| Filename | Exact Size (bytes) | Size (MiB) | MD5 Checksum | Local Status |
| --- | ---: | ---: | --- | --- |
| `Benchmarking Dataset.zip` | `1,569,536,122` | 1,496.83 MiB | `852520f16faf65f4704ee06bd82561fa` | Pending download |
| `Dataset.zip` | `1,576,115,314` | 1,503.10 MiB | `89307871ac2f08f4a8f3a7da1f18db31` | Pending download |
| `Data tree.txt` | `4,133` | 0.004 MiB | `a56d8d3964bb2352d5ebb706c7a763dc` | **Inspected** (`ai_model/research/zenodo_14827784_data_tree.txt`) |

**Combined ZIP download size:** `3,145,655,569` bytes (~2.93 GiB compressed; expect ~6+ GiB required if both ZIPs and extracted trees coexist on disk).

---

## 3. Verified Metadata & Annotation Interpretation

From Zenodo description, accompanying *Scientific Data* abstract/index, and project annotation interpretation:

- **Image count (declared):** **6,313** intraoral RGB images
- **Declared task:** **Object detection** (bounding boxes around teeth with visible decay)
- **Dataset class labels:**
  - **`d`** = primary tooth with visible decay (suspected affected primary tooth)
  - **`D`** = permanent tooth with visible decay (suspected affected permanent tooth)
- **What these labels do NOT represent:**
  - They do **not** indicate disease severity (e.g., early vs. advanced / ICDAS stage).
  - They do **not** provide exact pixel-level lesion segmentation masks.
  - They do **not** provide FDI individual tooth numbering (11–48).
  - They do **not** determine clinical treatment requirements.
- **Declared annotation formats:**
  - YOLO (`.txt`)
  - COCO (`.json`)
  - Pascal VOC (`.xml`)
  - LabelMe (`.json`)
- **Declared capture scope (from paper summary):** Individuals aged 10–24 years, mixed and permanent dentitions, captured with mobile/smartphone cameras with and without cheek retractors.

> **Important Honesty Check:** Because the ZIP archives have not yet been extracted locally, exact verified image counts, exact numeric class-ID mappings (`0`/`1` → `d`/`D`), per-split counts, bounding-box counts per class, image resolution distributions, duplicate rates, and participant-level leakage are **NOT yet audited**. Use the separate external-drive / cloud-notebook workflow in [dataset_audit_workflow.md](dataset_audit_workflow.md) before training.

---

## 4. Verified Archive Directory Layout (from `Data tree.txt`)

```text
├── Benchmarking Dataset/
│   ├── train/  (coco/, images/, labelme/, pascal/, yolo/)
│   ├── valid/  (coco/, images/, labelme/, pascal/, yolo/)
│   └── test/   (coco/, images/, labelme/, pascal/, yolo/)
└── Dataset/
    ├── Annotations/
    │   ├── Darknet_YOLO/  (no_retractors/, pilot/, retractors/) x 5 views
    │   ├── Labelme/       (no_retractors/, pilot/, retractors/) x 5 views
    │   ├── MS_coco/
    │   └── pascal-voc/    (no_retractors/, pilot/, retractors/) x 5 views
    └── Images/
        ├── no_retractors/ (Frontal/Frontal/, Left_Lateral/Left_Lateral/, Mandibular/Mandibular/, Maxillary_Occlusal/Maxillary_Occlusal/, Right_Lateral/Right_Lateral/)
        ├── pilot/         (5 views)
        └── retractors/    (5 views)
```

Five intraoral view folders are present:
1. `Frontal`
2. `Left_Lateral`
3. `Right_Lateral`
4. `Maxillary_Occlusal`
5. `Mandibular`

**Preprocessing note:** Notice the doubly nested view folders under `Dataset/Images/no_retractors/<View>/<View>/`. Any loader using `Dataset/` rather than `Benchmarking Dataset/` should resolve images recursively rather than assuming a fixed depth.

---

## 5. Suitability & Known Risks for Our AI Task

| Aspect | Assessment |
| --- | --- |
| **Suitability for Caries Object Detection** | **High** — open-access, peer-reviewed *Scientific Data* descriptor, CC BY 4.0 license, standard multi-format bounding-box annotations, pre-split train/valid/test benchmark folder. |
| **Suitability for Tooth Numbering (FDI 11–48)** | **Not confirmed / excluded initially** — metadata specifies caries/decay object detection, not full individual tooth ID numbering. |
| **Suitability for Severity Grading (ICDAS 0–6)** | **Not confirmed / excluded initially** — must inspect downloaded annotation labels before assuming severity subclasses. |
| **Data-Leakage Risk** | **Must audit after download** — verify via SHA-256 and perceptual hashing that identical/near-duplicate images or same-subject frames do not span `train/`, `valid/`, and `test/`. |
| **Class Imbalance & Quality Risk** | **Must audit after download** — check primary vs. permanent lesion counts, empty labels, blur/glare, and retractor vs. non-retractor balance. |
| **Demographic Generalization** | **Limited** — cohort described as ages 10–24 years; does not represent young children or older adults broadly. |

---

## 6. Local Storage Blocker & Recommended Next Step

Local disk audit updated on **2026-12-22** (Phase 6 check):

| Drive | Free Space |
| --- | ---: |
| `C:` | **`0.71 GB`** |
| `D:` | **`2.32 GB`** |
| `E:` | **`1.10 GB`** |

No external drive was detected, and PyTorch is CPU-only (`2.8.0+cpu`, `cuda_available: False`).

**Recommended workflow for Phase 6 audit & Phase 3 training:**
1. Use **Option B (Google Colab)** via [phase6_colab_dataset_audit.ipynb](../ai_model/research/phase6_colab_dataset_audit.ipynb) to download **only** `Benchmarking Dataset.zip` directly into cloud storage, or **Option A** with an external drive (`≥ 10 GB` free).
2. Verify checksums with: `python ai_model/datasets/verify_dataset.py --file <path-to-zip>`.
3. Output canonical audit results to `docs/dataset_audit_results.json`, `ai_model/research/sample_annotations/`, and `ai_model/research/charts/`.

---

## 7. Alternative Public Dataset Noted (Radiographs — Not Primary)

For reference only (different imaging modality than our intraoral RGB photograph scope):
- *Intraoral Radiographic Database for Periapical Lesions, Restorations, and Tooth Decay Detection* on Mendeley Data (916 periapical radiographs, 2,487 annotations). **Not selected** for Module 1 because our project targets intraoral color photographs, not dental X-rays.
