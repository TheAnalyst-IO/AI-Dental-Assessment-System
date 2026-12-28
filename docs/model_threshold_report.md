# Model Confidence Threshold Report (Phase 8.4)

**Last Updated:** `2026-12-28`  
**Status:** **`PENDING VALIDATION-SPLIT EXECUTION`** (clean `valid/` split is in Google Colab, not on local `C:`).

---

## 1. Current Approved Server Configuration

- **Provisional threshold (`DENTAL_MODEL_CONFIDENCE`):** **`0.25`** (unchanged)
- **NMS IoU threshold (`DENTAL_MODEL_IOU`):** **`0.45`** (unchanged)
- **Per-class overrides (`DENTAL_MODEL_CONFIDENCE_D`, `DENTAL_MODEL_CONFIDENCE_d`):** Supported in backend; currently unset.
- **Test-set protection:** The `test/` split is **never** used for threshold tuning.

---

## 2. Thresholds Queued for Validation-Only Evaluation

Script ready: [analyze_validation_thresholds.py](../scripts/analyze_validation_thresholds.py) (contains a hard path guard refusing any `test` directory).

Evaluates **`[0.15, 0.25, 0.35, 0.50, 0.65]`** on **`clean_dataset/valid/`** (`201` images) at `IoU = 0.50` matching:

| Threshold | Overall P / R / F1 / Det. | Class `D` P / R / F1 / Det. | Class `d` P / R / F1 / Det. | Status |
| :---: | :---: | :---: | :---: | :---: |
| `0.15` | `PENDING` | `PENDING` | `PENDING` | Awaiting `valid/` |
| `0.25` | `PENDING` | `PENDING` | `PENDING` | Awaiting `valid/` |
| `0.35` | `PENDING` | `PENDING` | `PENDING` | Awaiting `valid/` |
| `0.50` | `PENDING` | `PENDING` | `PENDING` | Awaiting `valid/` |
| `0.65` | `PENDING` | `PENDING` | `PENDING` | Awaiting `valid/` |

> **Honesty rule:** No precision, recall, F1, or detection values have been fabricated. Execute in Google Colab:
> ```bash
> python analyze_validation_thresholds.py \
>   --weights /content/drive/MyDrive/AI-Dental-Assessment-System/Phase7/best.pt \
>   --valid-root /content/dental_audit/clean_dataset/valid \
>   --output /content/validation_threshold_analysis.json
> ```
