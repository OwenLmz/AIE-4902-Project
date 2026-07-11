from __future__ import annotations

import argparse
import hashlib
import json
import statistics
import time
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Evaluate a trained detector and benchmark latency")
    parser.add_argument("--model", required=True, type=Path)
    parser.add_argument("--data", default=Path("datasets/seat_final/data.yaml"), type=Path)
    parser.add_argument("--image-size", default=640, type=int)
    parser.add_argument("--device", default="0")
    parser.add_argument("--benchmark-device", default="cpu")
    parser.add_argument("--benchmark-images", default=20, type=int)
    parser.add_argument("--output", default=Path("outputs/model_evaluation.json"), type=Path)
    return parser.parse_args()


def main() -> int:
    from ultralytics import YOLO

    args = parse_args()
    model = YOLO(str(args.model))
    metrics = model.val(data=str(args.data), split="test", imgsz=args.image_size, device=args.device, verbose=False)
    test_dir = args.data.parent / "images" / "test"
    samples = sorted(path for path in test_dir.iterdir() if path.is_file())[: args.benchmark_images]
    latencies = []
    benchmark_model = YOLO(str(args.model))
    if samples:
        benchmark_model.predict(source=str(samples[0]), imgsz=args.image_size, device=args.benchmark_device, verbose=False)
    for image_path in samples:
        started = time.perf_counter()
        benchmark_model.predict(source=str(image_path), imgsz=args.image_size, device=args.benchmark_device, verbose=False)
        latencies.append(time.perf_counter() - started)
    per_class = {}
    class_indices = metrics.box.ap_class_index.tolist()
    for metric_index, class_id in enumerate(class_indices):
        class_name = metrics.names[int(class_id)]
        per_class[class_name] = {
            "precision": float(metrics.box.p[metric_index]),
            "recall": float(metrics.box.r[metric_index]),
            "map50": float(metrics.box.ap50[metric_index]),
            "map50_95": float(metrics.box.ap[metric_index]),
        }
    payload = {
        "model": str(args.model),
        "sha256": hashlib.sha256(args.model.read_bytes()).hexdigest(),
        "image_size": args.image_size,
        "map50": float(metrics.box.map50),
        "map50_95": float(metrics.box.map),
        "precision": float(metrics.box.mp),
        "recall": float(metrics.box.mr),
        "per_class": per_class,
        "benchmark_device": args.benchmark_device,
        "mean_latency_sec": statistics.mean(latencies) if latencies else None,
        "median_latency_sec": statistics.median(latencies) if latencies else None,
        "p95_latency_sec": sorted(latencies)[max(0, round(len(latencies) * 0.95) - 1)] if latencies else None,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(json.dumps(payload, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
