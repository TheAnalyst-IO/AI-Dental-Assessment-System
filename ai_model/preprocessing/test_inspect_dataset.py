# Dataset Audit Test Fixtures (Synthetic Unit Tests for inspect_dataset.py)
"""Verify audit script logic cleanly on tiny synthetic temp fixtures (NOT real data)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from ai_model.preprocessing.inspect_dataset import audit_benchmark_root


def _create_tiny_image(path: Path, color: tuple[int, int, int]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.new("RGB", (64, 48), color=color).save(path, format="JPEG")


def test_audit_script_detects_stats_duplicates_and_bad_boxes(tmp_path: Path) -> None:
    root = tmp_path / "Benchmarking Dataset"
    # train: 1 valid image + 1 valid label, 1 corrupt image, 1 orphan label
    _create_tiny_image(root / "train" / "images" / "img_001.jpg", (200, 210, 220))
    (root / "train" / "yolo").mkdir(parents=True, exist_ok=True)
    (root / "train" / "yolo" / "img_001.txt").write_text("0 0.5 0.5 0.4 0.4\n", encoding="utf-8")
    (root / "train" / "yolo" / "orphan_999.txt").write_text("1 0.5 0.5 0.2 0.2\n", encoding="utf-8")
    (root / "train" / "images" / "corrupt.jpg").write_bytes(b"not-a-real-jpeg")

    # valid: exact duplicate of img_001.jpg + invalid bbox line
    _create_tiny_image(root / "valid" / "images" / "dup_001.jpg", (200, 210, 220))
    (root / "valid" / "yolo").mkdir(parents=True, exist_ok=True)
    (root / "valid" / "yolo" / "dup_001.txt").write_text("1 1.5 0.5 0.2 0.2\n", encoding="utf-8")

    # test: empty label + labelme rectangle sample
    _create_tiny_image(root / "test" / "images" / "test_001.jpg", (120, 130, 140))
    (root / "test" / "yolo").mkdir(parents=True, exist_ok=True)
    (root / "test" / "yolo" / "test_001.txt").write_text("", encoding="utf-8")
    (root / "test" / "labelme").mkdir(parents=True, exist_ok=True)
    (root / "test" / "labelme" / "test_001.json").write_text(
        json.dumps({"shapes": [{"label": "D", "shape_type": "rectangle", "points": [[1, 1], [10, 10]]}]}),
        encoding="utf-8",
    )

    samples_dir = tmp_path / "samples"
    charts_dir = tmp_path / "charts"
    result = audit_benchmark_root(root, sample_dir=samples_dir, chart_dir=charts_dir, max_samples=4)

    overall = result["overall"]
    assert overall["total_images"] == 4
    assert overall["corrupt_images"] == 1
    assert overall["usable_images"] == 3
    assert overall["orphan_yolo_labels"] == 1
    assert overall["empty_yolo_labels"] == 1
    assert overall["invalid_yolo_boxes"] == 1
    assert overall["exact_duplicate_groups_across_splits"] == 1
    assert overall["participant_leakage_verifiable"] is False
    assert overall["labelme_label_counts"] == {"D": 1}
    assert result["splits"]["test"]["labelme"]["shape_types"] == {"rectangle": 1}
    assert len(result["saved_sample_visualizations"]) == 1
    assert all(Path(p).is_file() for p in result["saved_sample_visualizations"])
