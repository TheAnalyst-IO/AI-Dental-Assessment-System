"""Check local disk space and verify Zenodo 14827784 dataset archive checksums.

Does NOT automatically download multi-gigabyte archives so users do not
accidentally exhaust local disk space.
"""
from __future__ import annotations

import argparse
import hashlib
import shutil
from pathlib import Path
from typing import Dict, Tuple

EXPECTED_FILES: Dict[str, Tuple[int, str]] = {
    "Benchmarking Dataset.zip": (1_569_536_122, "852520f16faf65f4704ee06bd82561fa"),
    "Dataset.zip": (1_576_115_314, "89307871ac2f08f4a8f3a7da1f18db31"),
    "Data tree.txt": (4_133, "a56d8d3964bb2352d5ebb706c7a763dc"),
}

MIN_RECOMMENDED_FREE_BYTES_BOTH = 7 * 1024**3  # ~3 GiB zip + ~3 GiB extracted + margin
MIN_RECOMMENDED_FREE_BYTES_BENCHMARK = 4 * 1024**3  # ~1.5 GiB zip + ~1.5 GiB extracted + margin


def compute_md5(path: Path, chunk_size: int = 1024 * 1024) -> str:
    digest = hashlib.md5()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(chunk_size), b""):
            digest.update(chunk)
    return digest.hexdigest()


def check_disk_space(target_dir: Path) -> None:
    usage = shutil.disk_usage(target_dir)
    free_gb = usage.free / (1024**3)
    print(f"Target directory: {target_dir}")
    print(f"Free disk space : {free_gb:.2f} GiB")
    if usage.free < MIN_RECOMMENDED_FREE_BYTES_BENCHMARK:
        print(
            "STATUS: INSUFFICIENT SPACE even for Benchmarking Dataset.zip + extraction "
            "(recommend >= 4.0 GiB free; >= 7.0 GiB for both archives)."
        )
    elif usage.free < MIN_RECOMMENDED_FREE_BYTES_BOTH:
        print(
            "STATUS: Enough space for Benchmarking Dataset.zip + extraction (~3.0 GiB), "
            "but NOT recommended for both archives simultaneously."
        )
    else:
        print("STATUS: Sufficient free space for downloading and extracting both archives.")


def verify_file(file_path: Path) -> int:
    if not file_path.is_file():
        print(f"ERROR: File not found: {file_path}")
        return 1
    expected = EXPECTED_FILES.get(file_path.name)
    if expected is None:
        print(f"WARNING: Unknown filename '{file_path.name}'. Known files: {list(EXPECTED_FILES)}")
        return 2
    expected_size, expected_md5 = expected
    actual_size = file_path.stat().st_size
    actual_md5 = compute_md5(file_path)
    print(f"File       : {file_path.name}")
    print(f"Size       : {actual_size} bytes (expected {expected_size})")
    print(f"MD5        : {actual_md5} (expected {expected_md5})")
    if actual_size == expected_size and actual_md5 == expected_md5:
        print("RESULT     : MATCH")
        return 0
    print("RESULT     : MISMATCH")
    return 1


def main() -> int:
    parser = argparse.ArgumentParser(description="Check disk space and verify Zenodo 14827784 files.")
    parser.add_argument("--dir", type=Path, default=Path(__file__).resolve().parent, help="Directory to check.")
    parser.add_argument("--file", type=Path, default=None, help="Specific downloaded file to checksum-verify.")
    args = parser.parse_args()

    check_disk_space(args.dir)
    if args.file is not None:
        return verify_file(args.file)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
