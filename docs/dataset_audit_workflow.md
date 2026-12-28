# External Drive / Cloud Notebook Dataset Audit Workflow

**Purpose:** Safely download, verify, and audit **only `Benchmarking Dataset.zip`** (`1.46 GiB`) from Zenodo record `14827784` **without** filling the local Windows system drive (`C:` has **`0.71 GB` free** as of `2026-12-22`), and **before** any model training begins.

---

## Option B — Google Colab Notebook (Recommended Now)

No external drive is currently attached to the workstation. Open [phase6_colab_dataset_audit.ipynb](../ai_model/research/phase6_colab_dataset_audit.ipynb) in Google Colab:

1. Run **Cell 1** to inspect actual runtime disk (`df -h /content`), RAM (`free -h`), and GPU (`nvidia-smi`, `torch.cuda.is_available()`).
2. Run **Cell 2** to download `Benchmarking Dataset.zip` directly from the official Zenodo API (`https://zenodo.org/api/records/14827784/files/Benchmarking%20Dataset.zip/content`) and verify exact size (`1,569,536,122` bytes) and MD5 (`852520f16faf65f4704ee06bd82561fa`).
3. Run **Cell 3** to extract into `/content/dental_audit/extracted/`.
4. Run **Cell 4** — upload `ai_model/preprocessing/inspect_dataset.py` and execute the full audit.
5. Run **Cell 5** to visually inspect generated charts and genuine sample bounding-box images inline.
6. Run **Cell 6** to download the lightweight `phase6_audit_outputs.zip` (JSON + charts + 8 preview JPEGs only — never raw dataset archives) and unpack into:
   - `docs/dataset_audit_results.json`
   - `ai_model/research/sample_annotations/`
   - `ai_model/research/charts/`

---

## Option A — External Drive (Alternative)

If attaching an external USB/SSD drive with **`≥ 10 GB` free**:

```powershell
# 1. Verify free space & downloaded archive MD5
python ai_model/datasets/verify_dataset.py --dir "F:\dental_data" --file "F:\dental_data\Benchmarking Dataset.zip"

# 2. Extract Benchmarking Dataset.zip onto the external drive, then audit
python ai_model/preprocessing/inspect_dataset.py `
  --root "F:\dental_data\Benchmarking Dataset" `
  --output "docs/dataset_audit_results.json" `
  --samples-dir "ai_model/research/sample_annotations" `
  --charts-dir "ai_model/research/charts" `
  --max-samples 8
```

---

## Why Only `Benchmarking Dataset.zip` (Not Both Archives)?

- `Benchmarking Dataset.zip` (`1,496.83 MiB`) already preserves the official `train/`, `valid/`, and `test/` splits with all four annotation formats (`yolo/`, `coco/`, `pascal/`, `labelme/`) and `images/`.
- `Dataset.zip` (`1,503.10 MiB`) is the unsplit view-grouped archive; skipping it avoids doubling download size and storage pressure during Phase 6 audit.

---

## Mandatory Post-Audit Review Before Training

- Confirm real image counts, corrupt images, empty/orphan/invalid boxes, and `d` vs `D` class distribution.
- Check exact SHA-256 and `dHash` near-duplicate cross-split counts.
- Explicitly note whether participant-level leakage can be verified (filename heuristics alone cannot prove participant separation).
- Confirm visually on `sample_annotations/*.jpg` that boxes enclose affected teeth (`d`/`D`), not micro-lesion polygons or severity grades.
- Update [dataset_audit_report.md](dataset_audit_report.md) and [ai_model_selection.md](ai_model_selection.md) with observed numbers **before** training any model.
