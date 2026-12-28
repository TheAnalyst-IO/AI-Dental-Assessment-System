# Inference API Documentation (Phase 8)

**Base Prefix:** `/api/v1`  
**Interactive OpenAPI Docs:** `http://127.0.0.1:8000/docs`

---

## Endpoints

### `GET /api/v1/models/status`
Returns real runtime availability, checkpoint metadata, verified class mapping, compute device, and server-approved threshold settings.

- Returns `available: false`, `status: "model_unavailable"` when `baseline_yolov8s_best.pt` is absent, corrupted, has mismatched `model.names`, or `ultralytics` is not installed.
- Key fields: `available`, `status`, `active_model_name`, `active_model_version`, `architecture`, `checkpoint_sha256`, `checkpoint_size_bytes`, `class_mapping` (`{"0": "D", "1": "d"}`), `device`, `cuda_available`, `available_ram_mb`, `default_confidence_threshold`, `iou_threshold`, `load_time_ms`, `evaluation_metrics`, `message`.

### `GET /api/v1/models/metrics`
Returns the verified Phase 7 test evaluation metrics (unmodified) alongside training configuration and `checkpoint_available`.

### `POST /api/v1/images/upload`
Multipart upload (`file`, optional `case_id`). Enforces extension allowlist (`.jpg`, `.jpeg`, `.png`, `.webp`), MIME allowlist, `10 MB` limit, Pillow integrity decode, SHA-256 checksum, and UUID storage outside the frontend (`storage/uploads/`). Original files are never altered.

### `POST /api/v1/assessments`
Runs real YOLOv8s inference (or persists honest `model_unavailable` when unconfigured).

Request JSON:
```json
{
  "image_id": 42,
  "case_id": 9
}
```
*(Optional `confidence_threshold` retained strictly for backward API compatibility; normal UI always uses server configuration `DENTAL_MODEL_CONFIDENCE`.)*

Response JSON (when model is loaded):
- `status`: `"completed"` (or `"model_unavailable"` / `"failed"`)
- `model_available`: `true`
- `has_visualization`: `true`
- `predictions`: structured object containing `model_name`, `model_version`, `device`, `image_width`, `image_height`, `confidence_threshold`, `iou_threshold`, `inference_time_ms`, `total_detections`, `count_D`, `count_d`, `detections` (`[{class_id, class_name, confidence, bbox_xyxy}]`), and `disclaimer_required: true`.
- `disclaimer`: required Phase 8 professional-review disclaimer.

### `GET /api/v1/assessments/{assessment_id}`
Returns saved assessment metadata and structured prediction JSON from the database.

### `GET /api/v1/assessments/{assessment_id}/visualization`
Streams the annotated JPEG prediction image safely from `storage/predictions/` using strict path-containment validation. Returns `404` when no visualization exists.

---

## Environment Variables

| Variable | Default | Description |
| --- | --- | --- |
| `DENTAL_MODEL_PATH` | `../ai_model/models/baseline_yolov8s_best.pt` | Server-controlled path to checkpoint (never user-supplied) |
| `DENTAL_MODEL_DEVICE` | `auto` | `auto`, `cpu`, or `cuda` |
| `DENTAL_MODEL_CONFIDENCE` | `0.25` | Approved production confidence threshold (retained per Phase 8.4 validation analysis) |
| `DENTAL_MODEL_IOU` | `0.45` | NMS IoU threshold |
| `DENTAL_MODEL_IMGSZ` | `640` | Inference image size matching training |
| `DENTAL_MODEL_CONFIDENCE_D` | unset | Optional validation-tuned threshold override for Class `D` |
| `DENTAL_MODEL_CONFIDENCE_d` | unset | Optional validation-tuned threshold override for Class `d` |

---

## PDF Assessment Report Behavior (Phase 8.6.1 Update)

`POST /api/v1/reports` generates non-diagnostic ReportLab PDFs containing:
- Case metadata, original uploaded image, annotated AI prediction image (when available)
- Model name (`YOLOv8s`), version (`baseline_phase7`), device, threshold (`0.25`), latency, `D`/`d` counts, individual boxes & confidence scores
- Exact `D`/`d` legend (`D = permanent-tooth category`, `d = primary-tooth category`)
- Phase 7 test evaluation reference, dataset citation, reviewer notes, and mandatory professional-review disclaimer
- **Removed (Phase 8.6.1):** Case-linked `"Educational Treatment-Planning Information (Non-Prescriptive)"` / `"Possible Early-Stage Decay"` sections are **never** attached to generated assessment reports because the AI model does not classify decay stage, severity, or treatment needs.
