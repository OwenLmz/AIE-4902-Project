from __future__ import annotations

import argparse
import sys

from src.config import ConfigError, load_config
from src.detector import DetectorError, ensure_model
from src.input_sources import InputSourceError
from src.pipeline import PipelineError, run_pipeline


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Smart Campus final image algorithm runner")
    parser.add_argument("--config", default="config.yaml", help="Path to config.yaml")
    parser.add_argument("--source", default=None, help="Image, image directory, video, or RTSP URL")
    parser.add_argument("--image", default=None, help="Backward-compatible alias for --source")
    parser.add_argument("--camera-id", default=None, help="Camera identifier from seat_config")
    parser.add_argument("--sample-interval-sec", type=float, default=None, help="Video/RTSP sampling interval")
    parser.add_argument("--device", default=None, help="cpu, 0, or another Ultralytics device value")
    parser.add_argument("--model", default=None, help="Override model path")
    parser.add_argument("--max-frames", type=int, default=None, help="Stop after N sampled frames")
    parser.add_argument("--save-annotated", action="store_true", help="Save annotated frames under outputs/annotated")
    parser.add_argument("--dry-run", action="store_true", help="Do not write Redis/MySQL")
    parser.add_argument("--skip-mysql", action="store_true", help="Use fallback seats and skip MySQL")
    parser.add_argument("--skip-redis", action="store_true", help="Skip Redis state read/write")
    parser.add_argument("--download-model-only", action="store_true", help="Download configured model and exit")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        config = load_config(args.config)
        if args.download_model_only:
            ensure_model(args.model or config["paths"]["model"], auto_download=True)
            print(f"Model ready: {args.model or config['paths']['model']}")
            return 0
        results = run_pipeline(
            config=config,
            dry_run=args.dry_run,
            skip_mysql=args.skip_mysql,
            skip_redis=args.skip_redis,
            source=args.source or args.image,
            camera_id=args.camera_id,
            sample_interval_sec=args.sample_interval_sec,
            device=args.device,
            model_path=args.model,
            max_frames=args.max_frames,
            save_annotated=args.save_annotated,
        )
        print(f"Finished. Generated {len(results)} latest seat rows.")
        return 0
    except (ConfigError, DetectorError, InputSourceError, PipelineError) as exc:
        print(f"[ERROR] {exc}")
        return 1
    except KeyboardInterrupt:
        print("Interrupted.")
        return 130


if __name__ == "__main__":
    sys.exit(main())
