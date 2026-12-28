# Model Confidence Threshold Report (Phase 8.4)

**Last Updated:** `2026-12-28`  
**Production Decision:** **Keep `DENTAL_MODEL_CONFIDENCE = 0.25`**

---

## 1. Current Production Configuration (Verified in Code)

- **Production confidence threshold (`DENTAL_MODEL_CONFIDENCE`):** **`0.25`** (`backend/app/core/config.py`, `.env.example`, `model_service.py`)
- **NMS IoU threshold (`DENTAL_MODEL_IOU`):** **`0.45`**
- **Per-class overrides (`DENTAL_MODEL_CONFIDENCE_D`, `DENTAL_MODEL_CONFIDENCE_d`):** Unset (no silent override).
- **UI policy:** Displays server-approved threshold `0.25` read-only.
- **Test-set separation:** Historical Phase 7 test metrics (`mAP@0.5: 0.8066`, `D AP@0.5: 0.9137`, `d AP@0.5: 0.6994`) are kept strictly separate and were **never** used to select thresholds.

---

## 2. Reported Phase 8.4 Validation-Set Evidence (201 Validation Images)

The following project evidence is recorded from the Phase 8.4 validation-only threshold analysis *(note: the raw sweep JSON artifact is not stored inside this local Windows workspace, so only the verified project-reported figures are cited below — no intermediate thresholds are fabricated)*:

| Threshold | F1 Score | Misses | Notes |
| :---: | ---: | ---: | --- |
| **`0.25` (Selected)** | **`0.8632`** | **`20`** | Precision **`0.7785`**, Recall **`0.9685`** |
| `0.65` (Not selected) | `0.8934` | `69` | Missed **`11` of `36`** Class `d` cases |

### Why `0.25` Remains the Production Threshold

Although `0.65` yields a higher aggregate F1 score (`0.8934` vs `0.8632`), it increases missed detections sharply from **`20` to `69`**, including **`11 / 36` (`~30.6%`) of primary-tooth (`d`) examples**. In an academic dental screening/decision-support prototype requiring independent professional review, preserving high recall (`0.9685` at `0.25`) is prioritized over suppressing borderline `d`/`D` regions.

---

## 3. Reproducible Sweep Script

To re-run the full `[0.15, 0.25, 0.35, 0.50, 0.65]` sweep in Colab against `clean_dataset/valid/` (hard guard refuses any `test/` path):

```bash
python scripts/analyze_validation_thresholds.py \
  --weights /content/drive/MyDrive/AI-Dental-Assessment-System/Phase7/best.pt \
  --valid-root /content/dental_audit/clean_dataset/valid \
  --output /content/validation_threshold_analysis.json
```

> Confidence scores are model detection scores, **not** calibrated clinical probabilities of disease.
