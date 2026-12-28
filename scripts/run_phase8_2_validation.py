"""Local Phase 8.2 real dental validation runner (NO MOCKS, NO THRESHOLD EDITS).

Requires:
  1. ai_model/research/phase8_real_dental_samples.zip (created by package_phase8_real_samples.py)
  2. Live FastAPI backend running on http://127.0.0.1:8000 with baseline_yolov8s_best.pt loaded
  3. (Optional) Vite frontend running on http://127.0.0.1:5173 for UI screenshots

Saves genuine originals, GT bbox overlays, predicted overlays, comparison JSON, and Markdown report.
"""
from __future__ import annotations

import hashlib
import io
import json
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Tuple

import httpx
from PIL import Image, ImageDraw
from pypdf import PdfReader

REPO_ROOT = Path(__file__).resolve().parents[1]
SAMPLE_ZIP = REPO_ROOT / "ai_model" / "research" / "phase8_real_dental_samples.zip"
OUT_DIR = REPO_ROOT / "ai_model" / "research" / "phase8_real_predictions"
OUT_JSON = REPO_ROOT / "docs" / "real_dental_image_validation.json"
OUT_MD = REPO_ROOT / "docs" / "real_dental_image_validation.md"
BACKEND_URL = "http://127.0.0.1:8000"

COLORS = {"D": (2, 132, 199), "d": (217, 119, 6)}


def yolo_to_xyxy(label_text: str, w: int, h: int) -> List[Dict[str, Any]]:
    boxes = []
    class_map = {"0": "D", "1": "d"}
    for line in label_text.splitlines():
        parts = line.strip().split()
        if len(parts) < 5 or parts[0] not in class_map:
            continue
        xc, yc, bw, bh = (float(v) for v in parts[1:5])
        boxes.append(
            {
                "class_name": class_map[parts[0]],
                "bbox_xyxy": [
                    round((xc - bw / 2) * w, 1),
                    round((yc - bh / 2) * h, 1),
                    round((xc + bw / 2) * w, 1),
                    round((yc + bh / 2) * h, 1),
                ],
            }
        )
    return boxes


def compute_iou(a: List[float], b: List[float]) -> float:
    ix1, iy1 = max(a[0], b[0]), max(a[1], b[1])
    ix2, iy2 = min(a[2], b[2]), min(a[3], b[3])
    inter = max(0.0, ix2 - ix1) * max(0.0, iy2 - iy1)
    area_a = max(0.0, a[2] - a[0]) * max(0.0, a[3] - a[1])
    area_b = max(0.0, b[2] - b[0]) * max(0.0, b[3] - b[1])
    union = area_a + area_b - inter
    return round(inter / union, 4) if union > 0 else 0.0


def render_gt_overlay(img_bytes: bytes, gt_boxes: List[Dict[str, Any]], out_path: Path) -> None:
    with Image.open(io.BytesIO(img_bytes)) as im:
        rgb = im.convert("RGB")
        w, h = rgb.size
        draw = ImageDraw.Draw(rgb)
        stroke = max(2, min(6, int(round(min(w, h) / 220))))
        for box in gt_boxes:
            c = COLORS.get(box["class_name"], (16, 185, 129))
            x1, y1, x2, y2 = [int(round(v)) for v in box["bbox_xyxy"]]
            draw.rectangle([x1, y1, x2, y2], outline=c, width=stroke)
            draw.rectangle([x1, max(0, y1 - 18), min(w - 1, x1 + 60), max(18, y1)], fill=c)
            draw.text((x1 + 4, max(2, y1 - 15)), f"GT {box['class_name']}", fill=(255, 255, 255))
        rgb.save(out_path, format="JPEG", quality=92)


def main() -> int:
    if not SAMPLE_ZIP.is_file():
        raise SystemExit(
            f"Sample package not found: {SAMPLE_ZIP}\n"
            "Create it in Colab using scripts/package_phase8_real_samples.py and transfer it here first."
        )

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    results: Dict[str, Any] = {
        "validation_status": "completed",
        "validated_at_utc": datetime.now(timezone.utc).isoformat(),
        "sample_package": SAMPLE_ZIP.name,
        "samples": [],
    }

    with httpx.Client(base_url=BACKEND_URL, timeout=60.0) as client:
        ms = client.get("/api/v1/models/status").json()
        assert ms["available"] is True, f"Model is not ready: {ms}"
        results["model_status"] = {
            "model_name": ms["active_model_name"],
            "model_version": ms["active_model_version"],
            "device": ms["device"],
            "checkpoint_sha256": ms["checkpoint_sha256"],
            "confidence_threshold": ms["default_confidence_threshold"],
            "iou_threshold": ms["iou_threshold"],
        }

        with zipfile.ZipFile(SAMPLE_ZIP, "r") as zf:
            meta = json.loads(zf.read("metadata.json").decode("utf-8"))
            for item in meta["samples"]:
                role = item["role"]
                img_name = item["image_filename"]
                lbl_name = item["label_filename"]
                img_bytes = zf.read(f"images/{img_name}")
                lbl_text = zf.read(f"labels/{lbl_name}").decode("utf-8")
                sha_orig = hashlib.sha256(img_bytes).hexdigest()

                # Save genuine original + GT overlay
                orig_out = OUT_DIR / f"{role}_original_{img_name}"
                orig_out.write_bytes(img_bytes)
                gt_boxes = yolo_to_xyxy(lbl_text, item["width_px"], item["height_px"])
                gt_out = OUT_DIR / f"{role}_ground_truth.jpg"
                render_gt_overlay(img_bytes, gt_boxes, gt_out)

                # Create case, upload, run REAL YOLOv8s inference via backend
                case = client.post(
                    "/api/v1/cases",
                    json={"title": f"Phase 8.2 Real Validation ({role})", "description": f"Genuine valid/ sample: {img_name}"},
                ).json()
                upload = client.post(
                    "/api/v1/images/upload",
                    data={"case_id": str(case["id"])},
                    files={"file": (img_name, img_bytes, "image/jpeg" if img_name.lower().endswith((".jpg", ".jpeg")) else "image/png")},
                ).json()
                assert upload["sha256_checksum"] == sha_orig

                # Verify original bytes served by API are completely unaltered
                served_orig = client.get(f"/api/v1/images/{upload['id']}/content").content
                assert hashlib.sha256(served_orig).hexdigest() == sha_orig

                assess = client.post("/api/v1/assessments", json={"image_id": upload["id"], "case_id": case["id"]}).json()
                assert assess["status"] == "completed"
                pred = assess["predictions"]
                dets = pred["detections"]

                vis_bytes = client.get(f"/api/v1/assessments/{assess['id']}/visualization").content
                pred_out = OUT_DIR / f"{role}_predicted.jpg"
                pred_out.write_bytes(vis_bytes)

                # PDF generation verification
                rep = client.post(
                    "/api/v1/reports",
                    json={"case_id": case["id"], "assessment_id": assess["id"], "include_original_image": True},
                ).json()
                pdf_bytes = client.get(f"/api/v1/reports/{rep['id']}/download").content
                pdf_text = " ".join(" ".join((p.extract_text() or "") for p in PdfReader(io.BytesIO(pdf_bytes)).pages).split())
                pdf_out = OUT_DIR / f"{role}_report.pdf"
                pdf_out.write_bytes(pdf_bytes)

                # Compare predicted boxes against GT boxes (same-class best IoU)
                matches = []
                for gt in gt_boxes:
                    best_iou = 0.0
                    best_conf = None
                    for det in dets:
                        if det["class_name"] == gt["class_name"]:
                            score = compute_iou(gt["bbox_xyxy"], det["bbox_xyxy"])
                            if score > best_iou:
                                best_iou = score
                                best_conf = det["confidence"]
                    matches.append({"gt_class": gt["class_name"], "best_same_class_iou": best_iou, "matched_conf": best_conf})

                results["samples"].append(
                    {
                        "role": role,
                        "image_filename": img_name,
                        "dimensions": f"{item['width_px']}x{item['height_px']}",
                        "original_sha256": sha_orig,
                        "original_preserved": True,
                        "ground_truth_counts": item["ground_truth_counts"],
                        "ground_truth_boxes": gt_boxes,
                        "predicted_counts": {"total": pred["total_detections"], "D": pred["count_D"], "d": pred["count_d"]},
                        "predicted_boxes": dets,
                        "inference_time_ms": pred["inference_time_ms"],
                        "gt_to_pred_iou_matches": matches,
                        "pdf_bytes": len(pdf_bytes),
                        "pdf_contains_disclaimer": "do not constitute a confirmed diagnosis" in pdf_text.lower(),
                        "artifacts": {
                            "original": orig_out.name,
                            "ground_truth_overlay": gt_out.name,
                            "predicted_overlay": pred_out.name,
                            "pdf_report": pdf_out.name,
                        },
                    }
                )

    OUT_JSON.write_text(json.dumps(results, indent=2), encoding="utf-8")

    lines = [
        "# Real Dental Image Validation Report — Phase 8.2",
        "",
        f"**Status:** `completed`  ",
        f"**Validated At (UTC):** `{results['validated_at_utc']}`  ",
        f"**Model:** `{results['model_status']['model_name']}` (`{results['model_status']['model_version']}`, device `{results['model_status']['device']}`, conf `{results['model_status']['confidence_threshold']}`)",
        "",
        "| Role | Image | GT (D / d) | Pred (D / d) | Latency (ms) | Original Intact | PDF Verified |",
        "| --- | --- | :---: | :---: | ---: | :---: | :---: |",
    ]
    for s in results["samples"]:
        lines.append(
            f"| `{s['role']}` | `{s['image_filename']}` | {s['ground_truth_counts']['D']} / {s['ground_truth_counts']['d']} | "
            f"{s['predicted_counts']['D']} / {s['predicted_counts']['d']} | {s['inference_time_ms']} | "
            f"{s['original_preserved']} | {s['pdf_contains_disclaimer']} |"
        )
    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps(results, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
