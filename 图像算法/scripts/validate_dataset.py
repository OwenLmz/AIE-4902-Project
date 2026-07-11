from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path


IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}


def parse_label(path: Path) -> tuple[list[int], list[str]]:
    classes: list[int] = []
    errors: list[str] = []
    for line_number, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        parts = raw.split()
        if len(parts) != 5:
            errors.append(f"{path}:{line_number}: expected 5 values")
            continue
        try:
            class_id = int(parts[0])
            coords = [float(value) for value in parts[1:]]
        except ValueError:
            errors.append(f"{path}:{line_number}: non-numeric label")
            continue
        if class_id not in {0, 1}:
            errors.append(f"{path}:{line_number}: invalid class {class_id}")
        if any(value < 0.0 or value > 1.0 for value in coords) or coords[2] <= 0 or coords[3] <= 0:
            errors.append(f"{path}:{line_number}: invalid normalized box")
        classes.append(class_id)
    return classes, errors


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Validate the final YOLO dataset")
    parser.add_argument("--dataset", default=Path("datasets/seat_final"), type=Path)
    parser.add_argument("--report", default=None, type=Path)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    errors: list[str] = []
    hashes: dict[str, list[tuple[str, str]]] = defaultdict(list)
    counts = Counter()
    for split in ("train", "val", "test"):
        image_dir = args.dataset / "images" / split
        label_dir = args.dataset / "labels" / split
        if not image_dir.exists():
            errors.append(f"Missing image directory: {image_dir}")
            continue
        for image_path in sorted(path for path in image_dir.iterdir() if path.suffix.lower() in IMAGE_EXTENSIONS):
            counts[f"images:{split}"] += 1
            digest = hashlib.sha256(image_path.read_bytes()).hexdigest()
            hashes[digest].append((split, image_path.name))
            label_path = label_dir / f"{image_path.stem}.txt"
            if not label_path.exists():
                errors.append(f"Missing label: {label_path}")
                continue
            classes, label_errors = parse_label(label_path)
            errors.extend(label_errors)
            counts[f"labels:{split}"] += len(classes)
            for class_id in classes:
                counts[f"class:{split}:{class_id}"] += 1

    for digest, rows in hashes.items():
        split_names = {split for split, _ in rows}
        if len(split_names) > 1:
            errors.append(f"Exact image leakage across splits ({digest[:12]}): {rows}")

    report = {"valid": not errors, "counts": dict(counts), "errors": errors}
    report_path = args.report or args.dataset / "validation_report.json"
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["valid"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
