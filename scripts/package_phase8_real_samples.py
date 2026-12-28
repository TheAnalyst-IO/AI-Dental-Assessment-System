"""Colab helper: package 3 genuine validation images into phase8_real_dental_samples.zip.

Run inside Google Colab (or any environment holding clean_dataset/valid/):
    python package_phase8_real_samples.py \
        --clean-root /content/dental_audit/clean_dataset \
        --output /content/phase8_real_dental_samples.zip

Strictly uses the validation split (`valid/`), never `test/`.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from PIL import Image

IMAGE_EXTS = (".jpg", ".jpeg", ".png", ".webp")
CLASS_MAP = {"0": "D", "1": "d"}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_yolo_classes(label_path: Path) -> Tuple[int, int]:
    count_upper_d = 0
    count_lower_d = 0
    for line in label_path.read_text(encoding="utf-8", errors="ignore").splitlines():
        parts = line.strip().split()
        if len(parts) < 5:
            continue
        if parts[0] == "0":
            count_upper_d += 1
        elif parts[0] == "1":
            count_lower_d += 1
    return count_upper_d, count_lower_d


def find_image(images_dir: Path, stem: str) -> Optional[Path]:
    for ext in IMAGE_EXTS:
        candidate = images_dir / f"{stem}{ext}"
        if candidate.is_file():
            return candidate
    return None


def main() -> int:
    parser = argparse.ArgumentParser(description="Package 3 genuine validation samples for Phase 8.2.")
    parser.add_argument(
        "--clean-root",
        type=Path,
        default=Path("/content/dental_audit/clean_dataset"),
        help="Path to clean_dataset directory containing valid/images and valid/labels.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("/content/phase8_real_dental_samples.zip"),
        help="Output zip path.",
    )
    args = parser.parse_args()

    valid_images = args.clean_root / "valid" / "images"
    valid_labels = args.clean_root / "valid" / "labels"
    if not valid_images.is_dir() or not valid_labels.is_dir():
        raise SystemExit(f"Missing valid/images or valid/labels under {args.clean_root}")

    selected: Dict[str, Tuple[Path, Path, int, int]] = {}
    for lbl in sorted(valid_labels.glob("*.txt")):
        img = find_image(valid_images, lbl.stem)
        if img is None:
            continue
        n_D, n_d = parse_yolo_classes(lbl)
        if n_D > 0 and n_d == 0 and "D_only" not in selected:
            selected["D_only"] = (img, lbl, n_D, n_d)
        elif n_d > 0 and n_D == 0 and "d_only" not in selected:
            selected["d_only"] = (img, lbl, n_D, n_d)
        elif n_D > 0 and n_d > 0 and "both_D_and_d" not in selected:
            selected["both_D_and_d"] = (img, lbl, n_D, n_d)
        if len(selected) == 3:
            break

    if not selected:
        raise SystemExit("No valid D/d sample images found in valid/!")

    samples_meta: List[Dict[str, object]] = []
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(args.output, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for role, (img_path, lbl_path, n_D, n_d) in selected.items():
            with Image.open(img_path) as im:
                w, h = im.size
            zf.write(img_path, f"images/{img_path.name}")
            zf.write(lbl_path, f"labels/{lbl_path.name}")
            samples_meta.append(
                {
                    "role": role,
                    "split": "valid",
                    "image_filename": img_path.name,
                    "label_filename": lbl_path.name,
                    "width_px": w,
                    "height_px": h,
                    "sha256": sha256_file(img_path),
                    "ground_truth_counts": {"D": n_D, "d": n_d},
                }
            )

        metadata = {
            "package_name": "phase8_real_dental_samples",
            "created_at_utc": datetime.now(timezone.utc).isoformat(),
            "source_split": "valid",
            "note": "Do NOT use test data for tuning. Genuine validation samples only.",
            "class_mapping": CLASS_MAP,
            "class_descriptions": {
                "D": "Permanent tooth with visible decay (bounding box around affected tooth)",
                "d": "Primary tooth with visible decay (bounding box around affected tooth)",
            },
            "dataset_citation": {
                "title": "Annotated intraoral image dataset for dental caries detection",
                "authors": "Ahmed, S. M. F., Ghori, M. H., Khalid, A., Nooruddin, A., Adnan, N., Lal, A., & Umer, F.",
                "year": 2025,
                "zenodo_doi": "https://doi.org/10.5281/zenodo.14827784",
                "dataset_license": "CC BY 4.0",
                "paper_doi": "https://doi.org/10.1038/s41597-025-05647-9",
                "paper_license": "CC BY-NC-ND 4.0",
            },
            "samples": samples_meta,
        }
        zf.writestr("metadata.json", json.dumps(metadata, indent=2))

    print(f"Created {args.output} ({args.output.stat().st_size:,} bytes) with {len(samples_meta)} sample(s).")
    print(json.dumps(samples_meta, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
