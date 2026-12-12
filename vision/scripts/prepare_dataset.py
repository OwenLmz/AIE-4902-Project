from __future__ import annotations

import argparse
import hashlib
import json
import random
import shutil
import zipfile
from dataclasses import dataclass
from pathlib import Path


IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
VIDEO_EXTENSIONS = {".mp4", ".mov", ".avi", ".mkv", ".m4v"}
SEED = 4902

# Match the original folder name for video slices without renaming release assets.
LEGACY_VIDEO_SLICE_FOLDER = "\u89c6\u9891\u5207\u7247"


@dataclass(frozen=True)
class Asset:
    source: str
    category: str
    path: Path


def _fixed_zip_name(name: str) -> str:
    try:
        return name.encode("cp437").decode("utf-8")
    except (UnicodeEncodeError, UnicodeDecodeError):
        return name


def _safe_stem(value: str) -> str:
    cleaned = "".join(char if char.isascii() and char.isalnum() else "_" for char in value)
    return cleaned.strip("_") or "asset"


def extract_archive(archive: Path, work_dir: Path) -> tuple[list[Asset], list[Path]]:
    images: list[Asset] = []
    videos: list[Path] = []
    extracted = work_dir / "extracted"
    extracted.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(archive) as bundle:
        for index, info in enumerate(bundle.infolist()):
            if info.is_dir():
                continue
            fixed = _fixed_zip_name(info.filename)
            basename = Path(fixed).name
            if fixed.startswith("__MACOSX/") or basename.startswith("._") or basename == ".DS_Store":
                continue
            suffix = Path(fixed).suffix.lower()
            if suffix not in IMAGE_EXTENSIONS | VIDEO_EXTENSIONS:
                continue

            category = "synthetic" if "/AI " in fixed else "video_slice" if LEGACY_VIDEO_SLICE_FOLDER in fixed else "real"
            output = extracted / f"{index:04d}_{_safe_stem(Path(fixed).stem)}{suffix}"
            with bundle.open(info) as source, output.open("wb") as target:
                shutil.copyfileobj(source, target)
            if suffix in IMAGE_EXTENSIONS:
                images.append(Asset(source=fixed, category=category, path=output))
            else:
                videos.append(output)
    return images, videos


def perceptual_hash(frame) -> int:
    import cv2
    import numpy as np

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    resized = cv2.resize(gray, (32, 32), interpolation=cv2.INTER_AREA)
    dct = cv2.dct(np.float32(resized))[:8, :8]
    threshold = float(dct[1:, 1:].mean())
    bits = dct.flatten() > threshold
    result = 0
    for bit in bits:
        result = (result << 1) | int(bit)
    return result


def extract_video_frames(
    videos: list[Path],
    work_dir: Path,
    interval_sec: float,
    max_per_video: int,
    duplicate_distance: int,
) -> list[Asset]:
    import cv2

    output_dir = work_dir / "video_frames"
    output_dir.mkdir(parents=True, exist_ok=True)
    assets: list[Asset] = []
    for video_index, video in enumerate(sorted(videos)):
        capture = cv2.VideoCapture(str(video))
        if not capture.isOpened():
            print(f"[WARN] Cannot open video: {video}")
            continue
        fps = capture.get(cv2.CAP_PROP_FPS) or 25.0
        step = max(1, round(fps * interval_sec))
        frame_index = 0
        kept = 0
        previous_hash: int | None = None
        while kept < max_per_video:
            ok, frame = capture.read()
            if not ok:
                break
            if frame_index % step:
                frame_index += 1
                continue
            current_hash = perceptual_hash(frame)
            if previous_hash is not None and (current_hash ^ previous_hash).bit_count() <= duplicate_distance:
                frame_index += 1
                continue
            output = output_dir / f"video_{video_index:02d}_frame_{frame_index:07d}.jpg"
            cv2.imwrite(str(output), frame, [cv2.IMWRITE_JPEG_QUALITY, 92])
            assets.append(Asset(source=f"video_{video_index:02d}", category="video_frame", path=output))
            previous_hash = current_hash
            kept += 1
            frame_index += 1
        capture.release()
        print(f"Extracted {kept} representative frames from {video.name}")
    return assets


def split_assets(assets: list[Asset], video_count: int, seed: int) -> dict[str, list[Asset]]:
    rng = random.Random(seed)
    splits: dict[str, list[Asset]] = {"train": [], "val": [], "test": []}
    synthetic = [asset for asset in assets if asset.category == "synthetic"]
    video_assets = [asset for asset in assets if asset.category == "video_frame"]
    real_images = [asset for asset in assets if asset.category not in {"synthetic", "video_frame"}]
    splits["train"].extend(synthetic)

    video_sources = sorted({asset.source for asset in video_assets})
    video_split = {}
    if video_sources:
        video_split[video_sources[0]] = "train"
    if len(video_sources) > 1:
        video_split[video_sources[1]] = "val"
    if len(video_sources) > 2:
        video_split[video_sources[2]] = "test"
    for source in video_sources[3:]:
        video_split[source] = "train"
    for asset in video_assets:
        splits[video_split.get(asset.source, "train")].append(asset)

    rng.shuffle(real_images)
    for index, asset in enumerate(real_images):
        bucket = index / max(1, len(real_images))
        split = "train" if bucket < 0.7 else "val" if bucket < 0.85 else "test"
        splits[split].append(asset)
    return splits


def materialize_dataset(splits: dict[str, list[Asset]], output_dir: Path) -> dict[str, object]:
    manifest: dict[str, object] = {"seed": SEED, "classes": ["person", "seat_object"], "splits": {}}
    seen_hashes: set[str] = set()
    for split, assets in splits.items():
        image_dir = output_dir / "images" / split
        label_dir = output_dir / "labels" / split
        image_dir.mkdir(parents=True, exist_ok=True)
        label_dir.mkdir(parents=True, exist_ok=True)
        rows = []
        for index, asset in enumerate(assets):
            digest = hashlib.sha256(asset.path.read_bytes()).hexdigest()
            if digest in seen_hashes:
                continue
            seen_hashes.add(digest)
            suffix = asset.path.suffix.lower()
            filename = f"{split}_{index:05d}_{digest[:10]}{suffix}"
            target = image_dir / filename
            shutil.copy2(asset.path, target)
            rows.append({"file": filename, "source": asset.source, "category": asset.category, "sha256": digest})
        manifest["splits"][split] = rows

    dataset_path = output_dir.resolve().as_posix()
    yaml_text = (
        f"path: {dataset_path}\n"
        "train: images/train\n"
        "val: images/val\n"
        "test: images/test\n"
        "names:\n"
        "  0: person\n"
        "  1: seat_object\n"
    )
    (output_dir / "data.yaml").write_text(yaml_text, encoding="utf-8")
    (output_dir / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    return manifest


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Prepare the final AIE4902 YOLO dataset")
    parser.add_argument("--archive", required=True, type=Path)
    parser.add_argument("--output", default=Path("datasets/seat_final"), type=Path)
    parser.add_argument("--work-dir", default=Path("datasets/_prepare_work"), type=Path)
    parser.add_argument("--frame-interval", default=2.0, type=float)
    parser.add_argument("--min-video-frames", default=150, type=int)
    parser.add_argument("--max-per-video", default=120, type=int)
    parser.add_argument("--duplicate-distance", default=6, type=int)
    parser.add_argument("--seed", default=SEED, type=int)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if not args.archive.exists():
        raise FileNotFoundError(args.archive)
    args.work_dir.mkdir(parents=True, exist_ok=True)
    images, videos = extract_archive(args.archive, args.work_dir)
    frames = extract_video_frames(videos, args.work_dir, args.frame_interval, args.max_per_video, args.duplicate_distance)
    if len(frames) < args.min_video_frames and args.frame_interval > 1.0:
        shutil.rmtree(args.work_dir / "video_frames", ignore_errors=True)
        frames = extract_video_frames(videos, args.work_dir, 1.0, args.max_per_video, args.duplicate_distance)
    if args.output.exists():
        shutil.rmtree(args.output)
    manifest = materialize_dataset(split_assets(images + frames, len(videos), args.seed), args.output)
    counts = {name: len(rows) for name, rows in manifest["splits"].items()}
    print(f"Prepared dataset at {args.output}: {counts}")
    print("Next step: run scripts/auto_label.py and manually review val/test labels.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
