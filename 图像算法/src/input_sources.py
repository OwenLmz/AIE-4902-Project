from __future__ import annotations

import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import Iterator

from .types import FramePacket


IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
VIDEO_EXTENSIONS = {".mp4", ".mov", ".avi", ".mkv", ".m4v"}


class InputSourceError(RuntimeError):
    pass


def _image_packet(path: Path, index: int) -> FramePacket:
    import cv2

    frame = cv2.imread(str(path))
    if frame is None:
        raise InputSourceError(f"Cannot decode image: {path}")
    return FramePacket(frame=frame, source_name=path.name, detected_at=datetime.now(), frame_index=index)


def _iter_local_video(path: Path, sample_interval_sec: float, max_frames: int | None) -> Iterator[FramePacket]:
    import cv2

    capture = cv2.VideoCapture(str(path))
    if not capture.isOpened():
        raise InputSourceError(f"Cannot open video: {path}")
    base_time = datetime.now()
    frame_index = 0
    target_msec = 0.0
    try:
        while max_frames is None or frame_index < max_frames:
            capture.set(cv2.CAP_PROP_POS_MSEC, target_msec)
            ok, frame = capture.read()
            if not ok:
                break
            yield FramePacket(
                frame=frame,
                source_name=f"{path.name}#t={target_msec / 1000.0:.1f}s",
                detected_at=base_time + timedelta(milliseconds=target_msec),
                frame_index=frame_index,
            )
            frame_index += 1
            target_msec += max(0.1, sample_interval_sec) * 1000.0
    finally:
        capture.release()


def _iter_rtsp(
    source: str,
    sample_interval_sec: float,
    max_frames: int | None,
    reconnect_attempts: int,
    reconnect_delay_sec: float,
) -> Iterator[FramePacket]:
    import cv2

    emitted = 0
    failures = 0
    last_emitted = 0.0
    capture = None
    try:
        while max_frames is None or emitted < max_frames:
            if capture is None or not capture.isOpened():
                if failures > reconnect_attempts:
                    raise InputSourceError(f"RTSP connection failed after {reconnect_attempts} retries: {source}")
                if capture is not None:
                    capture.release()
                capture = cv2.VideoCapture(source)
                if not capture.isOpened():
                    failures += 1
                    time.sleep(reconnect_delay_sec)
                    continue
                failures = 0
            ok, frame = capture.read()
            if not ok:
                failures += 1
                capture.release()
                capture = None
                time.sleep(reconnect_delay_sec)
                continue
            now_mono = time.monotonic()
            if last_emitted and now_mono - last_emitted < sample_interval_sec:
                continue
            yield FramePacket(frame=frame, source_name=f"rtsp_frame_{emitted:06d}", detected_at=datetime.now(), frame_index=emitted)
            last_emitted = now_mono
            emitted += 1
    finally:
        if capture is not None:
            capture.release()


def iter_frames(
    source: str | Path,
    sample_interval_sec: float = 30.0,
    max_frames: int | None = None,
    reconnect_attempts: int = 5,
    reconnect_delay_sec: float = 3.0,
) -> Iterator[FramePacket]:
    source_text = str(source)
    if source_text.lower().startswith(("rtsp://", "rtsps://")):
        yield from _iter_rtsp(source_text, sample_interval_sec, max_frames, reconnect_attempts, reconnect_delay_sec)
        return

    path = Path(source)
    if not path.exists():
        raise InputSourceError(f"Input source does not exist: {path}")
    if path.is_dir():
        files = sorted(item for item in path.iterdir() if item.suffix.lower() in IMAGE_EXTENSIONS)
        if not files:
            raise InputSourceError(f"No supported images found in: {path}")
        for index, image_path in enumerate(files):
            if max_frames is not None and index >= max_frames:
                break
            yield _image_packet(image_path, index)
        return
    if path.suffix.lower() in IMAGE_EXTENSIONS:
        yield _image_packet(path, 0)
        return
    if path.suffix.lower() in VIDEO_EXTENSIONS:
        yield from _iter_local_video(path, sample_interval_sec, max_frames)
        return
    raise InputSourceError(f"Unsupported input source: {path}")
