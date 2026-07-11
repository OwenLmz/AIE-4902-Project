from __future__ import annotations

from datetime import datetime, timedelta

from .types import SeatConfig, SeatResult, SeatRuntimeState, format_datetime, parse_datetime


VALID_STATUS = {"free", "occupied", "suspected", "unavailable"}


def next_seat_state(
    seat: SeatConfig,
    detected_at: datetime,
    has_person: bool,
    has_object: bool,
    previous: SeatRuntimeState | None,
    suspect_threshold_min: int,
    empty_confirmations: int,
    image_name: str = "",
) -> tuple[SeatResult, SeatRuntimeState]:
    previous = previous or SeatRuntimeState()
    if previous.last_detected_at and detected_at <= previous.last_detected_at:
        detected_at = previous.last_detected_at
        status = "unavailable" if not seat.is_active else previous.status
        if not seat.is_active:
            has_person = False
            has_object = False
        object_only_since = previous.object_only_since
        suspect_duration = 0
        if object_only_since:
            suspect_duration = max(0, int((detected_at - object_only_since).total_seconds() // 60))
        state = SeatRuntimeState(
            status=status,
            object_only_since=object_only_since,
            empty_streak=previous.empty_streak,
            last_detected_at=detected_at,
        )
        result = SeatResult(
            seat_id=seat.seat_id,
            floor=seat.floor,
            zone=seat.zone,
            camera_id=seat.camera_id,
            roi_x1=seat.roi_x1,
            roi_y1=seat.roi_y1,
            roi_x2=seat.roi_x2,
            roi_y2=seat.roi_y2,
            detected_at=format_datetime(detected_at),
            has_person=has_person,
            has_object=has_object,
            status=status,
            suspect_duration=suspect_duration,
            object_only_since=format_datetime(object_only_since),
            empty_streak=previous.empty_streak,
            image_name=image_name,
        )
        return result, state

    object_only_since: datetime | None = None
    empty_streak = 0
    suspect_duration = 0

    if not seat.is_active:
        status = "unavailable"
        has_person = False
        has_object = False
    elif has_person:
        status = "occupied"
    elif has_object:
        object_only_since = previous.object_only_since or detected_at
        suspect_duration = max(0, int((detected_at - object_only_since).total_seconds() // 60))
        status = "suspected" if suspect_duration >= suspect_threshold_min else "occupied"
    else:
        empty_streak = previous.empty_streak + 1
        needs_confirmation = previous.status in {"occupied", "suspected"}
        if needs_confirmation and empty_streak < max(1, empty_confirmations):
            status = previous.status
            object_only_since = previous.object_only_since
            if object_only_since:
                suspect_duration = max(0, int((detected_at - object_only_since).total_seconds() // 60))
        else:
            status = "free"
            empty_streak = min(empty_streak, max(1, empty_confirmations))

    state = SeatRuntimeState(
        status=status,
        object_only_since=object_only_since,
        empty_streak=empty_streak,
        last_detected_at=detected_at,
    )
    result = SeatResult(
        seat_id=seat.seat_id,
        floor=seat.floor,
        zone=seat.zone,
        camera_id=seat.camera_id,
        roi_x1=seat.roi_x1,
        roi_y1=seat.roi_y1,
        roi_x2=seat.roi_x2,
        roi_y2=seat.roi_y2,
        detected_at=format_datetime(detected_at),
        has_person=has_person,
        has_object=has_object,
        status=status,
        suspect_duration=suspect_duration,
        object_only_since=format_datetime(object_only_since),
        empty_streak=empty_streak,
        image_name=image_name,
    )
    return result, state


def build_seat_result(
    seat: SeatConfig,
    detected_at: str,
    has_person: bool,
    has_object: bool,
    previous_suspect_min: int,
    sample_interval_min: int,
    suspect_threshold_min: int,
    image_name: str = "",
) -> SeatResult:
    """Backward-compatible helper used by the original unit tests and callers."""
    current = parse_datetime(detected_at) or datetime.now()
    previous_since = None
    if previous_suspect_min > 0:
        previous_since = current - timedelta(minutes=previous_suspect_min)
    elif has_object and not has_person:
        previous_since = current - timedelta(minutes=sample_interval_min)
    previous = SeatRuntimeState(
        status="occupied" if previous_suspect_min else "free",
        object_only_since=previous_since,
        last_detected_at=current - timedelta(minutes=sample_interval_min),
    )
    result, _ = next_seat_state(
        seat=seat,
        detected_at=current,
        has_person=has_person,
        has_object=has_object,
        previous=previous,
        suspect_threshold_min=suspect_threshold_min,
        empty_confirmations=1,
        image_name=image_name,
    )
    return result
