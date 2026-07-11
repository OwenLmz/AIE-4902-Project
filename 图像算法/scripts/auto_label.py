from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path


PERSON_CLASSES = {"person"}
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
}


def yolo_line(class_id: int, xyxy: list[float], width: int, height: int) -> str:
    x1, y1, x2, y2 = xyxy
    center_x = ((x1 + x2) / 2.0) / width
    center_y = ((y1 + y2) / 2.0) / height
    box_width = (x2 - x1) / width
    box_height = (y2 - y1) / height
    values = [max(0.0, min(1.0, value)) for value in (center_x, center_y, box_width, box_height)]
    return f"{class_id} " + " ".join(f"{value:.6f}" for value in values)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Create reviewable YOLO pseudo labels")
    parser.add_argument("--dataset", default=Path("datasets/seat_final"), type=Path)
    parser.add_argument("--teacher", default="yolov8x.pt")
    parser.add_argument("--confidence", default=0.20, type=float)
    parser.add_argument("--image-size", default=960, type=int)
    parser.add_argument("--device", default="0")
    parser.add_argument("--overwrite", action="store_true")
    parser.add_argument("--save-review", action="store_true", help="Save annotated val/test previews for human review")
    return parser.parse_args()


def main() -> int:
    from ultralytics import YOLO

    args = parse_args()
    model = YOLO(args.teacher)
    summary = Counter()
    review_rows = []
    for split in ("train", "val", "test"):
        image_dir = args.dataset / "images" / split
        label_dir = args.dataset / "labels" / split
        label_dir.mkdir(parents=True, exist_ok=True)
        for image_path in sorted(path for path in image_dir.iterdir() if path.is_file()):
            label_path = label_dir / f"{image_path.stem}.txt"
            if label_path.exists() and not args.overwrite:
                continue
            result = model.predict(
                source=str(image_path),
                conf=args.confidence,
                imgsz=args.image_size,
                device=args.device,
                verbose=False,
            )[0]
            height, width = result.orig_shape
            lines: list[str] = []
            review_boxes: list[tuple[int, float, list[float]]] = []
            low_confidence = 0
            if result.boxes is not None:
                for box in result.boxes:
                    class_name = str(result.names[int(box.cls[0].item())]).lower()
                    if class_name in PERSON_CLASSES:
                        target_id = 0
                    elif class_name in OBJECT_CLASSES:
                        target_id = 1
                    else:
                        continue
                    confidence = float(box.conf[0].item())
                    if confidence < 0.35:
                        low_confidence += 1
                    xyxy = box.xyxy[0].tolist()
                    lines.append(yolo_line(target_id, xyxy, width, height))
                    review_boxes.append((target_id, confidence, xyxy))
                    summary[(split, target_id)] += 1
            label_path.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="ascii")
            if args.save_review and split in {"val", "test"}:
                import cv2

                review_path = args.dataset / "review" / split / f"{image_path.stem}.jpg"
                review_path.parent.mkdir(parents=True, exist_ok=True)
                preview = result.orig_img.copy()
                for target_id, confidence, xyxy in review_boxes:
                    x1, y1, x2, y2 = (int(value) for value in xyxy)
                    color = (255, 120, 0) if target_id == 0 else (0, 165, 255)
                    label = "person" if target_id == 0 else "seat_object"
                    cv2.rectangle(preview, (x1, y1), (x2, y2), color, 2)
                    cv2.putText(
                        preview,
                        f"{label} {confidence:.2f}",
                        (x1, max(18, y1 - 5)),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.5,
                        color,
                        2,
                        cv2.LINE_AA,
                    )
                cv2.imwrite(str(review_path), preview)
            review_rows.append({
                "split": split,
                "image": image_path.name,
                "labels": len(lines),
                "low_confidence_labels": low_confidence,
                "requires_full_review": split in {"val", "test"},
            })

    report = {
        "teacher": args.teacher,
        "confidence": args.confidence,
        "counts": {f"{split}:{class_id}": count for (split, class_id), count in summary.items()},
        "review_queue": review_rows,
    }
    (args.dataset / "pseudo_label_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report["counts"], indent=2))
    print("Pseudo labels are not ground truth. Fully review val/test before reporting metrics.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
