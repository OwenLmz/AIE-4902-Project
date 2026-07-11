from __future__ import annotations

import argparse
import json
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Two-stage YOLOv8n fine-tuning")
    parser.add_argument("--data", default=Path("datasets/seat_final/data.yaml"), type=Path)
    parser.add_argument("--weights", default="yolov8n.pt")
    parser.add_argument("--image-size", default=640, type=int, choices=(640, 960))
    parser.add_argument("--batch", default=16, type=int)
    parser.add_argument("--stage-one-epochs", default=10, type=int)
    parser.add_argument("--total-epochs", default=100, type=int)
    parser.add_argument("--patience", default=20, type=int)
    parser.add_argument("--device", default="0")
    parser.add_argument("--project", default=Path("runs/seat_final"), type=Path)
    parser.add_argument("--seed", default=4902, type=int)
    return parser.parse_args()


def main() -> int:
    from ultralytics import YOLO

    args = parse_args()
    run_name = f"yolov8n_{args.image_size}"
    model = YOLO(args.weights)
    stage_one = model.train(
        data=str(args.data),
        epochs=args.stage_one_epochs,
        imgsz=args.image_size,
        batch=args.batch,
        device=args.device,
        seed=args.seed,
        deterministic=True,
        amp=True,
        freeze=10,
        patience=args.patience,
        project=str(args.project),
        name=f"{run_name}_stage1",
        exist_ok=True,
    )
    stage_one_best = Path(stage_one.save_dir) / "weights" / "best.pt"
    remaining = max(1, args.total_epochs - args.stage_one_epochs)
    model = YOLO(str(stage_one_best))
    stage_two = model.train(
        data=str(args.data),
        epochs=remaining,
        imgsz=args.image_size,
        batch=args.batch,
        device=args.device,
        seed=args.seed,
        deterministic=True,
        amp=True,
        freeze=0,
        patience=args.patience,
        project=str(args.project),
        name=f"{run_name}_stage2",
        exist_ok=True,
    )
    final_best = Path(stage_two.save_dir) / "weights" / "best.pt"
    summary = {"image_size": args.image_size, "stage_one_best": str(stage_one_best), "final_best": str(final_best)}
    (Path(stage_two.save_dir) / "training_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
