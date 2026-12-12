from __future__ import annotations

import csv
import json
import re
import time
from pathlib import Path
from typing import Iterable

from .detector import YoloDetector
from .geometry import detection_overlaps_seat
from .input_sources import iter_frames
from .state import next_seat_state
from .storage import MySQLStorage, RedisStorage, StorageError, seats_from_fallback
from .types import Detection, FramePacket, SeatConfig, SeatResult, SeatRuntimeState


CSV_FIELDS = [
    "seat_id",
    "floor",
    "zone",
    "camera_id",
    "roi_x1",
    "roi_y1",
    "roi_x2",
    "roi_y2",
    "detected_at",
    "has_person",
    "has_object",
    "status",
    "suspect_duration",
    "image_name",
]


class PipelineError(RuntimeError):
    pass


def classify_seat(
    seat: SeatConfig,
    detections: Iterable[Detection],
    person_classes: set[str],
    object_classes: set[str],
    overlap_threshold: float,
    person_confidence: float,
    object_confidence: float,
) -> tuple[bool, bool]:
    has_person = False
    has_object = False
    for detection in detections:
        if not detection_overlaps_seat(detection, seat, overlap_threshold):
            continue
        class_name = detection.class_name.lower()
        if class_name in person_classes and detection.confidence >= person_confidence:
            has_person = True
        if class_name in object_classes and detection.confidence >= object_confidence:
            has_object = True
    return has_person, has_object


def filter_business_detections(
    detections: Iterable[Detection],
    person_classes: set[str],
    object_classes: set[str],
    person_confidence: float,
    object_confidence: float,
) -> list[Detection]:
    filtered = []
    for detection in detections:
        class_name = detection.class_name.lower()
        if class_name in person_classes and detection.confidence >= person_confidence:
            filtered.append(detection)
        elif class_name in object_classes and detection.confidence >= object_confidence:
            filtered.append(detection)
    return filtered


def write_csv(results: list[SeatResult], outputs_dir: str | Path) -> Path:
    out_dir = Path(outputs_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "latest_seat_status.csv"
    temp_path = out_dir / ".latest_seat_status.csv.tmp"
    with temp_path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=CSV_FIELDS)
        writer.writeheader()
        for result in sorted(results, key=lambda item: item.seat_id):
            writer.writerow(result.csv_row())
    temp_path.replace(out_path)
    return out_path


def write_detections_json(
    packet: FramePacket,
    detections: list[Detection],
    outputs_dir: str | Path,
    inference_ms: float,
    filename: str = "latest_detections.json",
) -> Path:
    out_dir = Path(outputs_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / filename
    payload = {
        "source": packet.source_name,
        "detected_at": packet.detected_at.isoformat(timespec="seconds"),
        "frame_index": packet.frame_index,
        "inference_ms": round(inference_ms, 2),
        "detections": [
            {
                "class_name": detection.class_name,
                "confidence": round(detection.confidence, 4),
                "box": [round(value, 2) for value in detection.box],
            }
            for detection in detections
        ],
    }
    temp_path = out_dir / f".{filename}.tmp"
    temp_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    temp_path.replace(out_path)
    return out_path


def _safe_filename(value: str) -> str:
    return re.sub(r"[^A-Za-z0-9_.-]+", "_", value)[:80]


def save_annotated_frame(
    packet: FramePacket,
    detections: list[Detection],
    results: list[SeatResult],
    outputs_dir: str | Path,
) -> Path:
    import cv2

    frame = packet.frame.copy()
    for detection in detections:
        x1, y1, x2, y2 = (round(value) for value in detection.box)
        cv2.rectangle(frame, (x1, y1), (x2, y2), (255, 100, 0), 2)
        cv2.putText(
            frame,
            f"{detection.class_name} {detection.confidence:.2f}",
            (x1, max(18, y1 - 6)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55,
            (255, 100, 0),
            2,
            cv2.LINE_AA,
        )
    status_colors = {"free": (0, 180, 0), "occupied": (0, 0, 220), "suspected": (0, 165, 255), "unavailable": (120, 120, 120)}
    for result in results:
        color = status_colors.get(result.status, (255, 255, 255))
        cv2.rectangle(frame, (result.roi_x1, result.roi_y1), (result.roi_x2, result.roi_y2), color, 3)
        label = f"{result.seat_id} {result.status} {result.suspect_duration}m"
        cv2.putText(frame, label, (result.roi_x1, max(22, result.roi_y1 - 8)), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2, cv2.LINE_AA)
    output_dir = Path(outputs_dir) / "annotated"
    output_dir.mkdir(parents=True, exist_ok=True)
    source_stem = Path(packet.source_name.split("#", 1)[0]).stem
    output = output_dir / f"{packet.frame_index:06d}_{_safe_filename(source_stem)}.jpg"
    cv2.imwrite(str(output), frame, [cv2.IMWRITE_JPEG_QUALITY, 92])
    return output


def load_seats(config: dict, mysql: MySQLStorage | None, camera_id: str | None) -> list[SeatConfig]:
    if mysql is not None:
        try:
            seats = mysql.fetch_seats(camera_id=camera_id)
            if seats:
                print(f"Loaded {len(seats)} seats from MySQL seat_config.")
                return seats
        except Exception as exc:
            print(f"[WARN] MySQL seat_config read failed: {exc}")

    seats = seats_from_fallback(config)
    if camera_id:
        seats = [seat for seat in seats if seat.camera_id == camera_id]
    if seats:
        print(f"Using {len(seats)} fallback seats from config.yaml.")
    return seats


def validate_seats(seats: list[SeatConfig], packet: FramePacket) -> list[SeatConfig]:
    height, width = packet.frame.shape[:2]
    valid = []
    for seat in seats:
        if seat.roi_x1 < 0 or seat.roi_y1 < 0 or seat.roi_x2 <= seat.roi_x1 or seat.roi_y2 <= seat.roi_y1:
            print(f"[WARN] Invalid ROI for {seat.seat_id}: {seat.roi}")
            continue
        if seat.roi_x2 > width or seat.roi_y2 > height:
            print(f"[WARN] ROI for {seat.seat_id} exceeds frame {width}x{height}: {seat.roi}")
            continue
        valid.append(seat)
    return valid


def select_camera(seats: list[SeatConfig], camera_id: str | None, source: str) -> list[SeatConfig]:
    if camera_id:
        selected = [seat for seat in seats if seat.camera_id == camera_id]
        if not selected:
            raise PipelineError(f"No seats configured for camera_id={camera_id}")
        return selected
    camera_ids = sorted({seat.camera_id for seat in seats})
    if len(camera_ids) <= 1:
        return seats
    lowered = source.lower()
    matching = [seat for seat in seats if seat.camera_id.lower() in lowered]
    if matching:
        return matching
    raise PipelineError(f"Multiple camera IDs are configured ({camera_ids}); pass --camera-id explicitly.")


def initial_state_cache(
    seats: list[SeatConfig],
    redis_store: RedisStorage | None,
    mysql_store: MySQLStorage | None,
) -> dict[str, SeatRuntimeState]:
    states: dict[str, SeatRuntimeState] = {}
    mysql_states: dict[str, SeatRuntimeState] = {}
    if mysql_store is not None:
        try:
            mysql_states = mysql_store.get_states([seat.seat_id for seat in seats])
        except Exception as exc:
            print(f"[WARN] MySQL state restore failed: {exc}")
    for seat in seats:
        state = SeatRuntimeState()
        if redis_store is not None:
            try:
                state = redis_store.get_state(seat.seat_id)
            except StorageError as exc:
                print(f"[WARN] {exc}")
        if state.last_detected_at is None:
            state = mysql_states.get(seat.seat_id, state)
        states[seat.seat_id] = state
    return states


def run_pipeline(
    config: dict,
    dry_run: bool = False,
    skip_mysql: bool = False,
    skip_redis: bool = False,
    source: str | Path | None = None,
    camera_id: str | None = None,
    sample_interval_sec: float | None = None,
    device: str | None = None,
    model_path: str | Path | None = None,
    max_frames: int | None = None,
    save_annotated: bool = False,
    single_image: str | Path | None = None,
) -> list[SeatResult]:
    runtime = config["runtime"]
    model_config = config["model"]
    paths = config["paths"]
    selected_source = single_image or source or paths["images_dir"]
    selected_interval = float(sample_interval_sec if sample_interval_sec is not None else runtime["sample_interval_sec"])

    mysql = None if skip_mysql else MySQLStorage(config["mysql"])
    redis_store = None if skip_redis else RedisStorage(config["redis"], runtime["redis_ttl_sec"])
    seats = select_camera(load_seats(config, mysql, camera_id), camera_id, str(selected_source))
    if not seats:
        raise PipelineError("No seat_config records found and no fallback seats configured.")

    person_classes = {name.lower() for name in model_config.get("person_classes", ["person"])}
    object_classes = {name.lower() for name in model_config.get("object_classes", [])}
    person_confidence = float(runtime.get("person_confidence", runtime.get("confidence", 0.25)))
    object_confidence = float(runtime.get("object_confidence", runtime.get("confidence", 0.25)))
    detector = YoloDetector(
        model_path=model_path or paths["model"],
        confidence=min(person_confidence, object_confidence),
        image_size=int(runtime["image_size"]),
        device=device or runtime.get("device", "cpu"),
        auto_download=bool(model_config.get("auto_download", True)),
    )

    states = initial_state_cache(seats, redis_store, mysql)
    latest: dict[str, SeatResult] = {}
    inference_times: list[float] = []
    processed_frames = 0
    for packet in iter_frames(
        selected_source,
        sample_interval_sec=selected_interval,
        max_frames=max_frames,
        reconnect_attempts=int(runtime.get("rtsp_reconnect_attempts", 5)),
        reconnect_delay_sec=float(runtime.get("rtsp_reconnect_delay_sec", 3.0)),
    ):
        valid_seats = validate_seats(seats, packet)
        if not valid_seats:
            raise PipelineError("All configured seat ROIs are invalid for the input frame resolution.")
        started = time.perf_counter()
        detections = detector.detect_frame(packet.frame)
        inference_ms = (time.perf_counter() - started) * 1000.0
        inference_times.append(inference_ms)
        business_detections = filter_business_detections(
            detections,
            person_classes,
            object_classes,
            person_confidence,
            object_confidence,
        )
        frame_results: list[SeatResult] = []
        for seat in valid_seats:
            has_person, has_object = classify_seat(
                seat,
                business_detections,
                person_classes,
                object_classes,
                float(config.get("roi", {}).get("overlap_threshold", 0.3)),
                person_confidence,
                object_confidence,
            )
            result, state = next_seat_state(
                seat=seat,
                detected_at=packet.detected_at,
                has_person=has_person,
                has_object=has_object,
                previous=states.get(seat.seat_id),
                suspect_threshold_min=int(runtime["suspect_threshold_min"]),
                empty_confirmations=int(runtime.get("empty_confirmations", 2)),
                image_name=packet.source_name,
            )
            states[seat.seat_id] = state
            latest[seat.seat_id] = result
            frame_results.append(result)

        if not dry_run and redis_store is not None:
            try:
                redis_store.write_results(frame_results)
            except StorageError as exc:
                print(f"[WARN] {exc}")
        if not dry_run and mysql is not None:
            try:
                mysql.write_status_log(frame_results)
            except Exception as exc:
                print(f"[WARN] MySQL write failed: {exc}")

        write_csv(list(latest.values()), paths["outputs_dir"])
        write_detections_json(packet, detections, paths["outputs_dir"], inference_ms, "latest_raw_detections.json")
        write_detections_json(packet, business_detections, paths["outputs_dir"], inference_ms)
        if save_annotated:
            save_annotated_frame(packet, business_detections, frame_results, paths["outputs_dir"])
        processed_frames += 1
        print(
            f"Frame {packet.frame_index}: {len(business_detections)}/{len(detections)} business/raw detections, "
            f"{len(frame_results)} seats, {inference_ms:.1f} ms"
        )

    if not processed_frames:
        raise PipelineError(f"No frames were produced from input source: {selected_source}")
    average_ms = sum(inference_times) / len(inference_times)
    print(f"Processed {processed_frames} frames; average inference {average_ms:.1f} ms; output {paths['outputs_dir']}")
    return sorted(latest.values(), key=lambda item: item.seat_id)
