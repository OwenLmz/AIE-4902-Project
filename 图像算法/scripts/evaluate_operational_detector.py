from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path


OBJECT_CLASSES = {
    "backpack",
    "handbag",
    "suitcase",
    "book",
    "laptop",
    "cell phone",
    "bottle",
    "cup",
    "umbrella",
    "seat_object",
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Compare COCO and custom models in the two business classes")
    parser.add_argument("--model", required=True)
    parser.add_argument("--data", default=Path("datasets/seat_final/data.yaml"), type=Path)
    parser.add_argument("--image-size", default=960, type=int)
    parser.add_argument("--device", default="0")
    parser.add_argument("--confidence", default=0.25, type=float)
    parser.add_argument("--iou", default=0.5, type=float)
    parser.add_argument("--output", required=True, type=Path)
    return parser.parse_args()


def iou(box_a: list[float], box_b: list[float]) -> float:
    x1 = max(box_a[0], box_b[0])
    y1 = max(box_a[1], box_b[1])
    x2 = min(box_a[2], box_b[2])
    y2 = min(box_a[3], box_b[3])
    intersection = max(0.0, x2 - x1) * max(0.0, y2 - y1)
    area_a = max(0.0, box_a[2] - box_a[0]) * max(0.0, box_a[3] - box_a[1])
    area_b = max(0.0, box_b[2] - box_b[0]) * max(0.0, box_b[3] - box_b[1])
    union = area_a + area_b - intersection
    return intersection / union if union > 0 else 0.0


def read_labels(path: Path, width: int, height: int) -> list[tuple[int, list[float]]]:
    labels = []
    if not path.exists():
        return labels
    for line in path.read_text(encoding="ascii").splitlines():
        class_id, cx, cy, box_width, box_height = (float(value) for value in line.split())
        x1 = (cx - box_width / 2.0) * width
        y1 = (cy - box_height / 2.0) * height
        x2 = (cx + box_width / 2.0) * width
        y2 = (cy + box_height / 2.0) * height
        labels.append((int(class_id), [x1, y1, x2, y2]))
    return labels


def mapped_class(name: str) -> int | None:
    normalized = name.lower()
    if normalized == "person":
        return 0
    if normalized in OBJECT_CLASSES:
        return 1
    return None


def main() -> int:
    from ultralytics import YOLO

    args = parse_args()
    model = YOLO(args.model)
    dataset_root = args.data.resolve().parent
    image_dir = dataset_root / "images" / "test"
    label_dir = dataset_root / "labels" / "test"
    counts: dict[int, dict[str, int]] = defaultdict(lambda: {"tp": 0, "fp": 0, "fn": 0})

    for image_path in sorted(path for path in image_dir.iterdir() if path.is_file()):
        result = model.predict(
            source=str(image_path),
            conf=args.confidence,
            imgsz=args.image_size,
            device=args.device,
            verbose=False,
        )[0]
        height, width = result.orig_shape
        truths = read_labels(label_dir / f"{image_path.stem}.txt", width, height)
        predictions: list[tuple[int, float, list[float]]] = []
        if result.boxes is not None:
            for box in result.boxes:
                class_name = str(result.names[int(box.cls[0].item())])
                class_id = mapped_class(class_name)
                if class_id is not None:
                    predictions.append((class_id, float(box.conf[0].item()), box.xyxy[0].tolist()))

        for class_id in (0, 1):
            class_truths = [box for truth_class, box in truths if truth_class == class_id]
            matched = set()
            class_predictions = sorted(
                (prediction for prediction in predictions if prediction[0] == class_id),
                key=lambda prediction: prediction[1],
                reverse=True,
            )
            for _, _, predicted_box in class_predictions:
                candidates = [
                    (iou(predicted_box, truth_box), index)
                    for index, truth_box in enumerate(class_truths)
                    if index not in matched
                ]
                best_iou, best_index = max(candidates, default=(0.0, -1))
                if best_iou >= args.iou:
                    matched.add(best_index)
                    counts[class_id]["tp"] += 1
                else:
                    counts[class_id]["fp"] += 1
            counts[class_id]["fn"] += len(class_truths) - len(matched)

    class_names = {0: "person", 1: "seat_object"}
    class_metrics = {}
    f1_values = []
    for class_id, name in class_names.items():
        values = counts[class_id]
        precision = values["tp"] / max(1, values["tp"] + values["fp"])
        recall = values["tp"] / max(1, values["tp"] + values["fn"])
        f1 = 2 * precision * recall / max(1e-12, precision + recall)
        f1_values.append(f1)
        class_metrics[name] = {**values, "precision": precision, "recall": recall, "f1": f1}

    payload = {
        "model": args.model,
        "confidence": args.confidence,
        "iou": args.iou,
        "image_size": args.image_size,
        "macro_f1": sum(f1_values) / len(f1_values),
        "per_class": class_metrics,
        "note": "Reference labels are teacher pseudo labels and are not manual ground truth.",
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(json.dumps(payload, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
