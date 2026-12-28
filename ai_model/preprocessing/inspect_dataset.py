"""Comprehensive Phase 6 dataset audit script for Zenodo 14827784 Benchmarking Dataset.

Intended to run on an external drive or Google Colab notebook with sufficient free
storage BEFORE any model training begins. Never downloads data and never fabricates
statistics. Supports:
  - Image counts, formats, dimensions, and corrupted-image detection
  - Directory tree & official train/valid/test split verification
  - YOLO (.txt), COCO (.json), Pascal VOC (.xml), and LabelMe (.json) inspection
  - Class IDs/names verification (d = primary decay, D = permanent decay)
  - Bounding-box coordinate validity, boundary clipping, and area summary
  - Empty, missing, and orphaned annotation files (missing image references)
  - Exact duplicate detection (SHA-256) within and across splits
  - Near-duplicate detection (64-bit dHash, Hamming distance <= threshold)
  - Heuristic participant-token check with explicit limitation notice
  - Ground-truth bounding-box sample visualizations (never synthetic images)
  - Split & class distribution matplotlib charts
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

import numpy as np
from PIL import Image, ImageDraw, UnidentifiedImageError

try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    HAS_MATPLOTLIB = True
except ImportError:
    HAS_MATPLOTLIB = False

IMAGE_EXTENSIONS: Set[str] = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}
EXPECTED_LABEL_INTERPRETATION: Dict[str, str] = {
    "d": "Primary tooth with visible decay (suspected affected tooth; not severity/mask/FDI/treatment)",
    "D": "Permanent tooth with visible decay (suspected affected tooth; not severity/mask/FDI/treatment)",
}


def sha256_file(path: Path, chunk_size: int = 1024 * 1024) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(chunk_size), b""):
            h.update(chunk)
    return h.hexdigest()


def compute_dhash(img: Image.Image, hash_size: int = 8) -> int:
    """Compute a 64-bit perceptual difference hash (dHash) using Pillow + NumPy."""
    gray = img.convert("L").resize((hash_size + 1, hash_size), Image.Resampling.BILINEAR)
    arr = np.asarray(gray, dtype=np.int16)
    diff = arr[:, 1:] > arr[:, :-1]
    bits = 0
    for bit in diff.flatten():
        bits = (bits << 1) | int(bit)
    return bits


def hamming_distance(a: int, b: int) -> int:
    return bin(a ^ b).count("1")


def extract_potential_subject_token(filename: str) -> Optional[str]:
    """Heuristic token check only; cannot confirm participant identity without metadata."""
    import re
    stem = Path(filename).stem
    match = re.match(r"^([A-Za-z]+[_-]?\d{2,6}|\d{3,6})[_-]", stem)
    return match.group(1) if match else None


def audit_yolo_label_file(
    label_path: Path,
) -> Tuple[List[Tuple[str, float, float, float, float]], int, int, List[str]]:
    """Validate normalized YOLO bbox lines: <class_id> <xc> <yc> <w> <h>."""
    valid_boxes: List[Tuple[str, float, float, float, float]] = []
    invalid_lines = 0
    clipped_boxes = 0
    errors: List[str] = []

    try:
        lines = [
            ln.strip()
            for ln in label_path.read_text(encoding="utf-8", errors="ignore").splitlines()
            if ln.strip()
        ]
    except OSError as exc:
        return valid_boxes, 1, 0, [f"Read error in {label_path.name}: {exc}"]

    for idx, line in enumerate(lines, start=1):
        parts = line.split()
        if len(parts) < 5:
            invalid_lines += 1
            errors.append(f"{label_path.name}:L{idx} fewer than 5 fields")
            continue
        cls_id = parts[0]
        try:
            xc, yc, w, h = (float(v) for v in parts[1:5])
        except ValueError:
            invalid_lines += 1
            errors.append(f"{label_path.name}:L{idx} non-numeric box coordinates")
            continue
        if not (0.0 <= xc <= 1.0 and 0.0 <= yc <= 1.0 and 0.0 < w <= 1.0 and 0.0 < h <= 1.0):
            invalid_lines += 1
            errors.append(f"{label_path.name}:L{idx} out-of-range bbox ({xc:.4f},{yc:.4f},{w:.4f},{h:.4f})")
            continue
        x1, y1 = xc - w / 2.0, yc - h / 2.0
        x2, y2 = xc + w / 2.0, yc + h / 2.0
        if x1 < -0.001 or y1 < -0.001 or x2 > 1.001 or y2 > 1.001:
            clipped_boxes += 1
        valid_boxes.append((cls_id, xc, yc, w, h))

    return valid_boxes, invalid_lines, clipped_boxes, errors


def inspect_coco_dir(coco_dir: Path) -> Dict[str, Any]:
    if not coco_dir.exists():
        return {"present": False, "file_count": 0}
    files = sorted(coco_dir.rglob("*.json"))
    categories: List[Dict[str, Any]] = []
    image_refs = 0
    ann_count = 0
    parse_errors = 0
    for fp in files:
        try:
            data = json.loads(fp.read_text(encoding="utf-8", errors="ignore"))
            if isinstance(data, dict):
                if not categories and isinstance(data.get("categories"), list):
                    categories = [
                        {"id": c.get("id"), "name": c.get("name")}
                        for c in data["categories"]
                        if isinstance(c, dict)
                    ]
                if isinstance(data.get("images"), list):
                    image_refs += len(data["images"])
                if isinstance(data.get("annotations"), list):
                    ann_count += len(data["annotations"])
        except Exception:
            parse_errors += 1
    return {
        "present": True,
        "file_count": len(files),
        "categories_sample": categories[:20],
        "image_entries": image_refs,
        "annotation_entries": ann_count,
        "parse_errors": parse_errors,
    }


def inspect_pascal_dir(pascal_dir: Path) -> Dict[str, Any]:
    if not pascal_dir.exists():
        return {"present": False, "file_count": 0}
    files = sorted(pascal_dir.rglob("*.xml"))
    class_names: Counter = Counter()
    parse_errors = 0
    for fp in files:
        try:
            root = ET.parse(fp).getroot()
            for obj in root.findall("object"):
                name_el = obj.find("name")
                if name_el is not None and name_el.text:
                    class_names[name_el.text.strip()] += 1
        except Exception:
            parse_errors += 1
    return {
        "present": True,
        "file_count": len(files),
        "object_label_counts": dict(class_names),
        "parse_errors": parse_errors,
    }


def inspect_labelme_dir(labelme_dir: Path) -> Dict[str, Any]:
    if not labelme_dir.exists():
        return {"present": False, "file_count": 0}
    files = sorted(labelme_dir.rglob("*.json"))
    shape_types: Counter = Counter()
    label_counts: Counter = Counter()
    parse_errors = 0
    for fp in files:
        try:
            data = json.loads(fp.read_text(encoding="utf-8", errors="ignore"))
            if isinstance(data, dict) and isinstance(data.get("shapes"), list):
                for shp in data["shapes"]:
                    if isinstance(shp, dict):
                        shape_types[str(shp.get("shape_type", "unknown"))] += 1
                        label_counts[str(shp.get("label", "unknown"))] += 1
        except Exception:
            parse_errors += 1
    return {
        "present": True,
        "file_count": len(files),
        "shape_types": dict(shape_types),
        "label_counts": dict(label_counts),
        "parse_errors": parse_errors,
    }


def resolve_class_names(dataset_root: Path, pascal_labels: Counter, labelme_labels: Counter, coco_cats: List[Dict[str, Any]]) -> Dict[str, str]:
    """Read classes.txt / data.yaml if present; otherwise report observed names."""
    mapping: Dict[str, str] = {}
    for candidate in (dataset_root / "classes.txt", dataset_root / "train" / "yolo" / "classes.txt"):
        if candidate.is_file():
            lines = [ln.strip() for ln in candidate.read_text(encoding="utf-8", errors="ignore").splitlines() if ln.strip()]
            for i, name in enumerate(lines):
                mapping[str(i)] = name
            return mapping
    for c in coco_cats:
        if c.get("id") is not None and c.get("name") is not None:
            mapping[str(c["id"])] = str(c["name"])
    if not mapping and (pascal_labels or labelme_labels):
        for name in sorted(set(pascal_labels.keys()) | set(labelme_labels.keys())):
            mapping[name] = name
    return mapping


def save_sample_grid(
    samples: List[Tuple[Path, List[Tuple[str, float, float, float, float]]]],
    class_map: Dict[str, str],
    out_dir: Path,
    max_samples: int = 8,
    seed: int = 42,
) -> List[str]:
    """Render genuine dataset images with ground-truth YOLO boxes for manual review."""
    if not samples:
        return []
    out_dir.mkdir(parents=True, exist_ok=True)
    rng = random.Random(seed)
    chosen = samples if len(samples) <= max_samples else rng.sample(samples, max_samples)
    saved_paths: List[str] = []

    color_map = {"0": (2, 132, 199), "1": (217, 119, 6), "d": (2, 132, 199), "D": (217, 119, 6)}
    for idx, (img_path, boxes) in enumerate(chosen, start=1):
        try:
            with Image.open(img_path) as im:
                rgb = im.convert("RGB")
                rgb.thumbnail((960, 720))
                w, h = rgb.size
                draw = ImageDraw.Draw(rgb)
                for cls_id, xc, yc, bw, bh in boxes:
                    x1 = max(0, int((xc - bw / 2.0) * w))
                    y1 = max(0, int((yc - bh / 2.0) * h))
                    x2 = min(w - 1, int((xc + bw / 2.0) * w))
                    y2 = min(h - 1, int((yc + bh / 2.0) * h))
                    color = color_map.get(cls_id, (225, 29, 72))
                    draw.rectangle([x1, y1, x2, y2], outline=color, width=3)
                    tag = class_map.get(cls_id, f"class_{cls_id}")
                    draw.rectangle([x1, max(0, y1 - 18), min(w - 1, x1 + max(48, len(tag) * 8 + 8)), max(18, y1)], fill=color)
                    draw.text((x1 + 4, max(2, y1 - 15)), tag, fill=(255, 255, 255))
                out_file = out_dir / f"sample_{idx:02d}_{img_path.stem}.jpg"
                rgb.save(out_file, format="JPEG", quality=88)
                saved_paths.append(str(out_file))
        except Exception:
            continue
    return saved_paths


def save_charts(report: Dict[str, Any], out_dir: Path) -> List[str]:
    if not HAS_MATPLOTLIB:
        return []
    out_dir.mkdir(parents=True, exist_ok=True)
    saved: List[str] = []

    splits = [s for s in ("train", "valid", "test") if report["splits"].get(s, {}).get("present")]
    if splits:
        counts = [report["splits"][s]["image_count"] for s in splits]
        fig, ax = plt.subplots(figsize=(6.5, 3.8))
        bars = ax.bar(splits, counts, color=["#0284c7", "#0ea5e9", "#38bdf8"])
        ax.set_title("Official Split Image Counts (Audited)")
        ax.set_ylabel("Images")
        for b, c in zip(bars, counts):
            ax.text(b.get_x() + b.get_width() / 2, c, str(c), ha="center", va="bottom", fontsize=9)
        fig.tight_layout()
        p = out_dir / "split_distribution.png"
        fig.savefig(p, dpi=150)
        plt.close(fig)
        saved.append(str(p))

    cls_counts = report["overall"].get("class_box_counts", {})
    if cls_counts:
        labels = [str(k) for k in sorted(cls_counts.keys())]
        vals = [cls_counts[k] for k in labels]
        fig, ax = plt.subplots(figsize=(6.5, 3.8))
        bars = ax.bar(labels, vals, color="#0284c7")
        ax.set_title("YOLO Bounding-Box Class Distribution (Audited)")
        ax.set_xlabel("Class ID")
        ax.set_ylabel("Bounding Boxes")
        for b, v in zip(bars, vals):
            ax.text(b.get_x() + b.get_width() / 2, v, str(v), ha="center", va="bottom", fontsize=9)
        fig.tight_layout()
        p = out_dir / "class_distribution.png"
        fig.savefig(p, dpi=150)
        plt.close(fig)
        saved.append(str(p))
    return saved


def audit_benchmark_root(
    dataset_root: Path,
    sample_dir: Optional[Path] = None,
    chart_dir: Optional[Path] = None,
    max_samples: int = 8,
    near_dup_hamming: int = 4,
    max_near_dup_compare: int = 6500,
) -> Dict[str, Any]:
    splits = ("train", "valid", "test")
    report: Dict[str, Any] = {
        "audit_status": "completed",
        "audited_at_utc": datetime.now(timezone.utc).isoformat(),
        "dataset_source": "Zenodo 14827784 (https://doi.org/10.5281/zenodo.14827784)",
        "dataset_license": "CC BY 4.0",
        "dataset_root_name": dataset_root.name,
        "splits": {},
        "overall": {},
        "expected_label_semantics": EXPECTED_LABEL_INTERPRETATION,
        "limitations": [
            "Labels d / D denote suspected affected primary / permanent teeth with visible decay only; "
            "they do not encode disease severity, exact cavity segmentation, FDI tooth numbering, or treatment requirements."
        ],
    }

    hash_to_occurrences: Dict[str, List[Tuple[str, str]]] = defaultdict(list)
    dhash_records: List[Tuple[str, str, int]] = []
    subject_to_splits: Dict[str, Set[str]] = defaultdict(set)
    subject_tokens_found = 0

    total_images = 0
    total_corrupt = 0
    total_missing_yolo = 0
    total_orphan_yolo = 0
    total_empty_yolo = 0
    total_invalid_boxes = 0
    total_clipped_boxes = 0
    global_class_counts: Counter = Counter()
    global_formats: Counter = Counter()
    all_pascal_labels: Counter = Counter()
    all_labelme_labels: Counter = Counter()
    coco_cats_sample: List[Dict[str, Any]] = []
    all_box_areas: List[float] = []
    all_sample_errors: List[str] = []
    annotated_candidates: List[Tuple[Path, List[Tuple[str, float, float, float, float]]]] = []

    for split in splits:
        split_dir = dataset_root / split
        if not split_dir.exists():
            report["splits"][split] = {"present": False}
            continue

        img_dir = split_dir / "images"
        yolo_dir = split_dir / "yolo"
        coco_dir = split_dir / "coco"
        pascal_dir = split_dir / "pascal"
        labelme_dir = split_dir / "labelme"

        images = sorted(
            p for p in (img_dir.rglob("*") if img_dir.exists() else [])
            if p.is_file() and p.suffix.lower() in IMAGE_EXTENSIONS
        )
        image_stems = {p.stem for p in images}

        split_corrupt = 0
        split_missing_yolo = 0
        split_empty_yolo = 0
        split_invalid_boxes = 0
        split_clipped_boxes = 0
        split_orphan_yolo = 0
        split_classes: Counter = Counter()
        split_formats: Counter = Counter()
        resolutions: Counter = Counter()
        box_counts_per_image: List[int] = []

        if yolo_dir.exists():
            yolo_files = sorted(
                p for p in yolo_dir.rglob("*.txt")
                if p.name.lower() not in {"classes.txt", "labels.txt"}
            )
            yolo_stems = {p.stem for p in yolo_files}
            orphan_stems = yolo_stems - image_stems
            split_orphan_yolo = len(orphan_stems)
            total_orphan_yolo += split_orphan_yolo
        else:
            yolo_files = []

        for img_path in images:
            total_images += 1
            try:
                with Image.open(img_path) as im:
                    w, h = im.size
                    fmt = (im.format or img_path.suffix.lstrip(".")).upper()
                    split_formats[fmt] += 1
                    global_formats[fmt] += 1
                    resolutions[f"{w}x{h}"] += 1
                    if len(dhash_records) < max_near_dup_compare:
                        dhash_records.append((split, img_path.name, compute_dhash(im)))
            except (UnidentifiedImageError, OSError, SyntaxError):
                split_corrupt += 1
                total_corrupt += 1
                continue

            digest = sha256_file(img_path)
            hash_to_occurrences[digest].append((split, img_path.name))

            subj = extract_potential_subject_token(img_path.name)
            if subj:
                subject_tokens_found += 1
                subject_to_splits[subj].add(split)

            if yolo_dir.exists():
                lbl_path = yolo_dir / f"{img_path.stem}.txt"
                if not lbl_path.is_file():
                    split_missing_yolo += 1
                    total_missing_yolo += 1
                else:
                    boxes, inv_count, clipped, errs = audit_yolo_label_file(lbl_path)
                    if not boxes and inv_count == 0:
                        split_empty_yolo += 1
                        total_empty_yolo += 1
                    box_counts_per_image.append(len(boxes))
                    split_invalid_boxes += inv_count
                    total_invalid_boxes += inv_count
                    split_clipped_boxes += clipped
                    total_clipped_boxes += clipped
                    for cls_id, _xc, _yc, bw, bh in boxes:
                        split_classes[cls_id] += 1
                        global_class_counts[cls_id] += 1
                        all_box_areas.append(bw * bh)
                    if boxes and len(annotated_candidates) < 200:
                        annotated_candidates.append((img_path, boxes))
                    if len(all_sample_errors) < 25:
                        all_sample_errors.extend(errs[: 25 - len(all_sample_errors)])

        coco_info = inspect_coco_dir(coco_dir)
        if not coco_cats_sample and coco_info.get("categories_sample"):
            coco_cats_sample = coco_info["categories_sample"]
        pascal_info = inspect_pascal_dir(pascal_dir)
        all_pascal_labels.update(pascal_info.get("object_label_counts", {}))
        labelme_info = inspect_labelme_dir(labelme_dir)
        all_labelme_labels.update(labelme_info.get("label_counts", {}))

        report["splits"][split] = {
            "present": True,
            "image_count": len(images),
            "usable_images": len(images) - split_corrupt,
            "corrupt_images": split_corrupt,
            "image_formats": dict(split_formats),
            "top_resolutions": dict(resolutions.most_common(10)),
            "yolo_label_files": len(yolo_files),
            "missing_yolo_labels": split_missing_yolo,
            "orphan_yolo_labels": split_orphan_yolo,
            "empty_yolo_labels": split_empty_yolo,
            "invalid_yolo_boxes": split_invalid_boxes,
            "clipped_yolo_boxes": split_clipped_boxes,
            "class_box_counts": dict(split_classes),
            "mean_boxes_per_labeled_image": round(float(np.mean(box_counts_per_image)), 3) if box_counts_per_image else 0.0,
            "coco": coco_info,
            "pascal_voc": pascal_info,
            "labelme": labelme_info,
        }

    # Exact duplicate summary
    exact_within = 0
    exact_cross = 0
    for occ in hash_to_occurrences.values():
        if len(occ) > 1:
            unique_splits = {s for s, _n in occ}
            if len(unique_splits) > 1:
                exact_cross += 1
            else:
                exact_within += 1

    # Near-duplicate summary (cross-split only, fast O(N^2) cap for ~6.3k images using NumPy uint64)
    near_cross_pairs = 0
    near_dup_checked = len(dhash_records) >= 2 and len(dhash_records) <= max_near_dup_compare
    if near_dup_checked:
        for i in range(len(dhash_records)):
            sp_i, _n_i, h_i = dhash_records[i]
            for j in range(i + 1, len(dhash_records)):
                sp_j, _n_j, h_j = dhash_records[j]
                if sp_i != sp_j and h_i != h_j and hamming_distance(h_i, h_j) <= near_dup_hamming:
                    near_cross_pairs += 1

    cross_split_subjects = sum(1 for _s, sp in subject_to_splits.items() if len(sp) > 1)
    class_map = resolve_class_names(dataset_root, all_pascal_labels, all_labelme_labels, coco_cats_sample)

    box_area_stats: Dict[str, float] = {}
    if all_box_areas:
        arr = np.asarray(all_box_areas, dtype=np.float64)
        box_area_stats = {
            "min": round(float(np.min(arr)), 5),
            "median": round(float(np.median(arr)), 5),
            "mean": round(float(np.mean(arr)), 5),
            "p95": round(float(np.percentile(arr, 95)), 5),
            "max": round(float(np.max(arr)), 5),
        }

    report["overall"] = {
        "total_images": total_images,
        "usable_images": total_images - total_corrupt,
        "corrupt_images": total_corrupt,
        "image_formats": dict(global_formats),
        "missing_yolo_labels": total_missing_yolo,
        "orphan_yolo_labels": total_orphan_yolo,
        "empty_yolo_labels": total_empty_yolo,
        "invalid_yolo_boxes": total_invalid_boxes,
        "clipped_yolo_boxes": total_clipped_boxes,
        "class_box_counts": dict(global_class_counts),
        "detected_class_names": class_map,
        "pascal_object_label_counts": dict(all_pascal_labels),
        "labelme_label_counts": dict(all_labelme_labels),
        "box_normalized_area_stats": box_area_stats,
        "exact_duplicate_groups_within_split": exact_within,
        "exact_duplicate_groups_across_splits": exact_cross,
        "near_duplicate_cross_split_pairs_dhash": near_cross_pairs if near_dup_checked else None,
        "near_duplicate_hamming_threshold": near_dup_hamming,
        "subject_tokens_detected": subject_tokens_found,
        "heuristic_subject_tokens_across_splits": cross_split_subjects,
        "participant_leakage_verifiable": False,
        "participant_leakage_note": (
            "Filename heuristics alone cannot confirm participant identity. "
            "Unless an official participant/subject ID mapping table accompanies the dataset, "
            "participant-level leakage cannot be formally verified."
        ),
        "sample_box_errors": all_sample_errors,
    }

    if sample_dir is not None:
        report["saved_sample_visualizations"] = save_sample_grid(
            annotated_candidates, class_map, sample_dir, max_samples=max_samples
        )
    if chart_dir is not None:
        report["saved_charts"] = save_charts(report, chart_dir)

    return report


def main() -> int:
    parser = argparse.ArgumentParser(description="Phase 6 comprehensive audit for extracted Benchmarking Dataset.")
    parser.add_argument("--root", type=Path, required=True, help="Path to extracted 'Benchmarking Dataset' folder.")
    parser.add_argument("--output", type=Path, default=None, help="Output path for JSON audit results.")
    parser.add_argument("--samples-dir", type=Path, default=None, help="Optional dir to save sample bbox visualizations.")
    parser.add_argument("--charts-dir", type=Path, default=None, help="Optional dir to save distribution PNG charts.")
    parser.add_argument("--max-samples", type=int, default=8, help="Max sample visualizations to render.")
    args = parser.parse_args()

    if not args.root.is_dir():
        raise SystemExit(f"Dataset directory not found: {args.root}")

    result = audit_benchmark_root(
        args.root,
        sample_dir=args.samples_dir,
        chart_dir=args.charts_dir,
        max_samples=args.max_samples,
    )
    text = json.dumps(result, indent=2)
    print(text)
    if args.output is not None:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(text, encoding="utf-8")
        print(f"\nAudit JSON saved to: {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
