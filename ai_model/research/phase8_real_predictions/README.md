# Phase 8.2 Real Dental Prediction Artifacts

**Status:** Empty (awaiting `ai_model/research/phase8_real_dental_samples.zip` transfer from Google Colab).

Once transferred, `scripts/run_phase8_2_validation.py` writes here:
- `<role>_original_<filename>` (unaltered validation photo)
- `<role>_ground_truth.jpg` (ground-truth `D`/`d` YOLO boxes)
- `<role>_predicted.jpg` (actual FastAPI YOLOv8s prediction overlay)
- `<role>_report.pdf` (generated PDF report)
