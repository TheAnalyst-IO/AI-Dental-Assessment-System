"""Phase 8.4 — Validation-only confidence threshold analysis for baseline YOLOv8s.

Evaluates confidence thresholds [0.15, 0.25, 0.35, 0.50, 0.65] strictly on the
clean VALIDATION split (valid/images + valid/labels). Never touches test/ and
never modifies model weights.

Usage (inside Google Colab or wherever clean_dataset/valid/ resides):
    python scripts/analyze_validation_thresholds.py \
        --weights /content/drive/MyDrive/AI-Dental-Assessment-System/Phase7/best.pt \
        --valid-root /content/dental_audit/clean_dataset/valid \
        --output docs/validation_threshold_analysis.json
"""
from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np
from PIL import Image

THRESHOLDS = [0.15, 0.25, 0.35, 0.50, 0.65]
CLASS_MAP = {0: "D", 1: "d"}
IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp"}


def load_gt_boxes(label_path: Path, w: int, h: int) -> List[Tuple[int, List[float]]]:
    boxes: List[Tuple[int, List[float]]] = []
    if not label_path.is_file():
        return boxes
    for line in label_path.read_text(encoding="utf-8", errors="ignore").splitlines():
        parts = line.strip().split()
        if len(parts) < 5:
            continue
        cls_id = int(parts[0])
        if cls_id not in CLASS_MAP:
            continue
        xc, yc, bw, bh = (float(v) for v in parts[1:5])
        boxes.append((cls_id, [(xc - bw / 2) * w, (yc - bh / 2) * h, (xc + bw / 2) * w, (yc + bh / 2) * h]))
    return boxes


def iou(a: List[float], b: List[float]) -> float:
    ix1, iy1 = max(a[0], b[0]), max(a[1], b[1])
    ix2, iy2 = min(a[2], b[2]), min(a[3], b[3])
    inter = max(0.0, ix2 - ix1) * max(0.0, iy2 - iy1)
    area_a = max(0.0, a[2] - a[0]) * max(0.0, a[3] - a[1])
    area_b = max(0.0, b[2] - b[0]) * max(0.0, b[3] - b[1])
    union = area_a + area_b - inter
    return inter / union if union > 0 else 0.0


def match_class_predictions(
    preds: List[Tuple[float, List[float]]],
    gts: List[List[float]],
    iou_thresh: float = 0.50,
) -> Tuple[int, int, int]:
    """Greedy confidence-sorted same-class matching at IoU >= iou_thresh."""
    matched_gt = set()
    tp = 0
    fp = 0
    for _conf, pbox in sorted(preds, key=lambda x: x[0], reverse=True):
        best_iou = 0.0
        best_idx = -1
        for gi, gbox in enumerate(gts):
            if gi in matched_gt:
                continue
            score = iou(pbox, gbox)
            if score > best_iou:
                best_iou = score
                best_idx = gi
        if best_idx >= 0 and best_iou >= iou_thresh:
            tp += 1
            matched_gt.add(best_idx)
        else:
            fp += 1
    fn = len(gts) - len(matched_gt)
    return tp, fp, fn


def compute_prf(tp: int, fp: int, fn: int) -> Dict[str, Any]:
    precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    f1 = (2 * precision * recall) / (precision + recall) if (precision + recall) > 0 else 0.0
    return {
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "detections": tp + fp,
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1": round(f1, 4),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Validation-only threshold sweep (never uses test/).")
    parser.add_argument("--weights", type=Path, required=True)
    parser.add_argument("--valid-root", type=Path, required=True, help="Path to clean_dataset/valid.")
    parser.add_argument("--imgsz", type=int, default=640)
    parser.add_argument("--iou-nms", type=float, default=0.45)
    parser.add_argument("--iou-match", type=float, default=0.50)
    parser.add_argument("--output", type=Path, default=Path("docs/validation_threshold_analysis.json"))
    args = parser.parse_args()

    if "test" in {p.lower() for p in args.valid_root.parts}:
        raise SystemExit("SAFETY STOP: Refusing to run threshold analysis on a 'test' split path!")

    img_dir = args.valid_root / "images"
    lbl_dir = args.valid_root / "labels"
    images = sorted(p for p in img_dir.iterdir() if p.is_file() and p.suffix.lower() in IMAGE_EXTS)
    if not images:
        raise SystemExit(f"No images found in {img_dir}")

    import torch
    from ultralytics import YOLO

    device = "cuda" if torch.cuda.is_available() else "cpu"
    if device == "cpu":
        torch.backends.mkldnn.enabled = False
    model = YOLO(str(args.weights))
    assert {int(k): str(v) for k, v in model.names.items()} == CLASS_MAP, f"Class mismatch: {model.names}"

    # Run inference ONCE at min(THRESHOLDS) per image, then filter cleanly.
    min_conf = min(THRESHOLDS)
    cache: List[Tuple[List[Tuple[int, List[float]]], List[Tuple[int, float, List[float]]]]] = []
    with torch.inference_mode():
        for img_path in images:
            with Image.open(img_path) as im:
                w, h = im.size
            gts = load_gt_boxes(lbl_dir / f"{img_path.stem}.txt", w, h)
            res = model.predict(
                source=str(img_path),
                imgsz=args.imgsz,
                conf=min_conf,
                iou=args.iou_nms,
                device=device,
                verbose=False,
            )
            preds: List[Tuple[int, float, List[float]]] = []
            if res and res[0].boxes is not None and len(res[0].boxes) > 0:
                for xyxy, cls_id, conf in zip(
                    res[0].boxes.xyxy.tolist(),
                    res[0].boxes.cls.tolist(),
                    res[0].boxes.conf.tolist(),
                ):
                    preds.append((int(round(cls_id)), float(conf), [float(v) for v in xyxy[:4]]))
            cache.append((gts, preds))

    sweep_results = []
    for thr in THRESHOLDS:
        per_class: Dict[str, Any] = {}
        tot_tp = tot_fp = tot_fn = 0
        for cid, cname in CLASS_MAP.items():
            c_tp = c_fp = c_fn = 0
            for gts, preds in cache:
                c_gts = [b for k, b in gts if k == cid]
                c_preds = [(cf, b) for k, cf, b in preds if k == cid and cf >= thr]
                tp, fp, fn = match_class_predictions(c_preds, c_gts, iou_thresh=args.iou_match)
                c_tp += tp
                c_fp += fp
                c_fn += fn
            per_class[cname] = compute_prf(c_tp, c_fp, c_fn)
            tot_tp += c_tp
            tot_fp += c_fp
            tot_fn += c_fn
        sweep_results.append(
            {
                "threshold": thr,
                "overall": compute_prf(tot_tp, tot_fp, tot_fn),
                "class_D": per_class["D"],
                "class_d": per_class["d"],
            }
        )

    payload = {
        "analysis_type": "validation_only_threshold_sweep",
        "analyzed_at_utc": datetime.now(timezone.utc).isoformat(),
        "split_used": "valid (test split NOT accessed)",
        "valid_image_count": len(images),
        "device": device,
        "iou_nms": args.iou_nms,
        "iou_match": args.iou_match,
        "thresholds": THRESHOLDS,
        "results": sweep_results,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(json.dumps(payload, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
