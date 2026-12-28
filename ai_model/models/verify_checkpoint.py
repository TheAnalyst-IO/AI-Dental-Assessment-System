"""Verify a transferred Phase 7 YOLOv8s checkpoint (SHA-256, size, and class map).

Usage:
    python ai_model/models/verify_checkpoint.py
    python ai_model/models/verify_checkpoint.py --path ai_model/models/baseline_yolov8s_best.pt
"""
from __future__ import annotations

import argparse
import hashlib
from pathlib import Path


def compute_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify trained YOLOv8s best.pt checkpoint.")
    parser.add_argument(
        "--path",
        type=Path,
        default=Path(__file__).resolve().parent / "baseline_yolov8s_best.pt",
        help="Path to checkpoint file.",
    )
    args = parser.parse_args()

    if not args.path.is_file():
        print(f"MISSING: Checkpoint not found at {args.path}")
        print("Transfer MyDrive/AI-Dental-Assessment-System/Phase7/best.pt to that path first.")
        return 1

    size_bytes = args.path.stat().st_size
    sha256 = compute_sha256(args.path)
    print(f"File   : {args.path}")
    print(f"Size   : {size_bytes:,} bytes ({size_bytes / (1024 * 1024):.2f} MiB)")
    print(f"SHA-256: {sha256}")

    try:
        from ultralytics import YOLO
    except ImportError:
        print("WARNING: 'ultralytics' is not installed — skipping class-map inspection.")
        return 0

    model = YOLO(str(args.path))
    names = getattr(model, "names", None)
    print(f"Classes: {names}")
    if dict(names) == {0: "D", 1: "d"}:
        print("RESULT : VERIFIED (0=D permanent, 1=d primary)")
        return 0
    print("RESULT : CLASS MAPPING MISMATCH (expected {0: 'D', 1: 'd'})")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
