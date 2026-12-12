from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path


PERSON_CLASSES = {"person"}
OBJECT_CLASSES = {"seat_object", "backpack", "handbag", "suitcase", "book", "laptop", "cell phone", "bottle", "cup", "umbrella"}
VISUAL_STATES = ("free", "occupied", "suspected")


def center_inside(box: list[float], roi: list[float]) -> bool:
    x1, y1, x2, y2 = box
    rx1, ry1, rx2, ry2 = roi
    center_x = (x1 + x2) / 2.0
    center_y = (y1 + y2) / 2.0
    return rx1 <= center_x <= rx2 and ry1 <= center_y <= ry2


def classify(detections: list[dict], roi: list[float], person_conf: float, object_conf: float) -> str:
    person = any(
        row["class_name"] in PERSON_CLASSES and row["confidence"] >= person_conf and center_inside(row["box"], roi)
        for row in detections
    )
    occupied_object = any(
        row["class_name"] in OBJECT_CLASSES and row["confidence"] >= object_conf and center_inside(row["box"], roi)
        for row in detections
    )
    if person:
        return "occupied"
    if occupied_object:
        return "suspected"
    return "free"


def metrics(expected: list[str], predicted: list[str]) -> dict:
    confusion = {truth: {guess: 0 for guess in VISUAL_STATES} for truth in VISUAL_STATES}
    for truth, guess in zip(expected, predicted):
        confusion[truth][guess] += 1
    class_rows = {}
    f1_values = []
    for label in VISUAL_STATES:
        tp = confusion[label][label]
        fp = sum(confusion[other][label] for other in VISUAL_STATES if other != label)
        fn = sum(confusion[label][other] for other in VISUAL_STATES if other != label)
        precision = tp / (tp + fp) if tp + fp else 0.0
        recall = tp / (tp + fn) if tp + fn else 0.0
        f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
        class_rows[label] = {"precision": precision, "recall": recall, "f1": f1, "support": sum(confusion[label].values())}
        f1_values.append(f1)
    correct = sum(confusion[label][label] for label in VISUAL_STATES)
    return {
        "accuracy": correct / len(expected) if expected else 0.0,
        "macro_f1": sum(f1_values) / len(f1_values),
        "classes": class_rows,
        "confusion_matrix": confusion,
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Evaluate seat-level visual states and calibrate thresholds")
    parser.add_argument("--model", required=True, type=Path)
    parser.add_argument("--benchmark", required=True, type=Path)
    parser.add_argument("--image-root", default=Path("."), type=Path)
    parser.add_argument("--image-size", default=640, type=int)
    parser.add_argument("--device", default="cpu")
    parser.add_argument("--output", default=Path("outputs/seat_state_evaluation.json"), type=Path)
    parser.add_argument("--sweep", action="store_true")
    return parser.parse_args()


def main() -> int:
    from ultralytics import YOLO

    args = parse_args()
    rows = json.loads(args.benchmark.read_text(encoding="utf-8"))
    if not isinstance(rows, list) or not rows:
        raise ValueError("Benchmark must be a non-empty JSON list")
    invalid = [row for row in rows if row.get("expected") not in VISUAL_STATES or len(row.get("roi", [])) != 4]
    if invalid:
        raise ValueError(f"Invalid benchmark rows: {len(invalid)}")

    model = YOLO(str(args.model))
    by_image: dict[str, list[dict]] = {}
    for image_name in sorted({str(row["image"]) for row in rows}):
        image_path = args.image_root / image_name
        result = model.predict(source=str(image_path), conf=0.10, imgsz=args.image_size, device=args.device, verbose=False)[0]
        detections = []
        if result.boxes is not None:
            for box in result.boxes:
                detections.append({
                    "class_name": str(result.names[int(box.cls[0].item())]).lower(),
                    "confidence": float(box.conf[0].item()),
                    "box": [float(value) for value in box.xyxy[0].tolist()],
                })
        by_image[image_name] = detections

    thresholds = [round(value / 100, 2) for value in range(15, 71, 5)] if args.sweep else [0.4]
    object_thresholds = thresholds if args.sweep else [0.25]
    expected = [row["expected"] for row in rows]
    best = None
    for person_conf in thresholds:
        for object_conf in object_thresholds:
            predicted = [classify(by_image[str(row["image"])], row["roi"], person_conf, object_conf) for row in rows]
            result_metrics = metrics(expected, predicted)
            candidate = {
                "person_confidence": person_conf,
                "object_confidence": object_conf,
                **result_metrics,
                "predictions": [
                    {"image": row["image"], "roi": row["roi"], "expected": row["expected"], "predicted": guess}
                    for row, guess in zip(rows, predicted)
                ],
            }
            if best is None or (candidate["macro_f1"], candidate["accuracy"]) > (best["macro_f1"], best["accuracy"]):
                best = candidate

    best["class_distribution"] = dict(Counter(expected))
    best["model"] = str(args.model)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(best, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({key: best[key] for key in ("person_confidence", "object_confidence", "accuracy", "macro_f1")}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
