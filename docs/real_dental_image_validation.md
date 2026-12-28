# Real Dental Image Validation Report — Phase 8.2

**Status:** **`PENDING SAMPLE TRANSFER`** (`phase8_real_dental_samples.zip` not yet transferred from Google Colab)  
**Last Checked:** `2026-12-28`

> **Honesty Statement:** Per strict validation rules, **real dental image validation is NOT marked complete** yet. Local evidence ZIPs in `Downloads/` contain only pre-rendered preview JPEGs (`_annotated.jpg`, `_gt_vs_pred.jpg`, `_excluded.jpg`), **not** unannotated `clean_dataset/valid/images/` + `clean_dataset/valid/labels/*.txt`. Synthetic test images are **not** counted as dental validation.

---

## 1. Local Check Findings

- `clean_dataset/valid/` is **not present** on this Windows workstation (`C:` **`0.26 GB` free**, `D:` `2.32 GB`, `E:` `2.20 GB`).
- Read-only inspection of `Downloads/phase6_4_1_bbox_recovery_evidence (1).zip` (`docs/clean_dataset_manifest.csv`) confirmed all 3 genuine sample categories **do exist** inside your Colab `clean_dataset/valid/` split (`201` total: `179` `D`-only, `6` `d`-only, `16` both `D+d`):
  1. **`D`-only:** `anonymous-frontalView-1727759245618.jpg` (`D=1, d=0`)
  2. **`d`-only:** `anonymous-frontalView-1727096382517.jpg` (`D=0, d=1`)
  3. **Both `D+d`:** `anonymous_003-007-1044-00_1731313465914_Mandibular_View.jpg` (`D=2, d=2`)
- Trained checkpoint remains **unchanged**: `ai_model/models/baseline_yolov8s_best.pt` (`22,522,858` bytes, SHA-256 `8d41fd991c51af1cea18afa60a6cb6a0ab717d1e509ccca66fe3b20be4280086`, `{0: 'D', 1: 'd'}`).

---

## 2. Exact Steps to Complete Phase 8.2

### Step A — Package 3 genuine validation samples in Google Colab
Upload and run [package_phase8_real_samples.py](../scripts/package_phase8_real_samples.py) inside the Colab session holding `/content/dental_audit/clean_dataset`:

```bash
python package_phase8_real_samples.py \
  --clean-root /content/dental_audit/clean_dataset \
  --output /content/phase8_real_dental_samples.zip
```

Download `phase8_real_dental_samples.zip` (typically `< 2 MB`!) and place it at:

```text
c:\AI-Dental-Assessment-System\ai_model\research\phase8_real_dental_samples.zip
```

*(Note: Because `C:` currently has only `0.26 GB` free, consider freeing a little space on `C:` before running PDF/image outputs — the 3 sample images themselves are tiny.)*

### Step B — Run live unmocked validation locally
Start FastAPI (`uvicorn app.main:app --host 127.0.0.1 --port 8000`) and run:

```powershell
python scripts/run_phase8_2_validation.py
```

This script will run real `baseline_yolov8s_best.pt` inference with **zero threshold modifications**, save originals + GT overlays + predicted overlays + PDFs in `ai_model/research/phase8_real_predictions/`, compute same-class IoU matches against ground truth, and overwrite this file and `docs/real_dental_image_validation.json` with **actual observed results**.
