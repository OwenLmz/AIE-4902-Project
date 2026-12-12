from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Any


DATETIME_FORMAT = "%Y-%m-%d %H:%M:%S"


def format_datetime(value: datetime | None) -> str:
    return value.strftime(DATETIME_FORMAT) if value else ""


def parse_datetime(value: str | datetime | None) -> datetime | None:
    if isinstance(value, datetime):
        return value
    if not value:
        return None
    try:
        return datetime.fromisoformat(str(value).replace("Z", "+00:00")).replace(tzinfo=None)
    except ValueError:
        return None


@dataclass(frozen=True)
class SeatConfig:
    seat_id: str
    floor: int
    zone: str
    camera_id: str
    roi_x1: int
    roi_y1: int
    roi_x2: int
    roi_y2: int
    is_active: bool = True

    @property
    def roi(self) -> tuple[float, float, float, float]:
        return (float(self.roi_x1), float(self.roi_y1), float(self.roi_x2), float(self.roi_y2))


@dataclass(frozen=True)
class Detection:
    class_name: str
    confidence: float
    x1: float
    y1: float
    x2: float
    y2: float

    @property
    def box(self) -> tuple[float, float, float, float]:
        return (self.x1, self.y1, self.x2, self.y2)


@dataclass(frozen=True)
class FramePacket:
    frame: Any
    source_name: str
    detected_at: datetime
    frame_index: int


@dataclass(frozen=True)
class SeatRuntimeState:
    status: str = "free"
    object_only_since: datetime | None = None
    empty_streak: int = 0
    last_detected_at: datetime | None = None


@dataclass(frozen=True)
class SeatResult:
    seat_id: str
    floor: int
    zone: str
    camera_id: str
    roi_x1: int
    roi_y1: int
    roi_x2: int
    roi_y2: int
    detected_at: str
    has_person: bool
    has_object: bool
    status: str
    suspect_duration: int
    object_only_since: str = ""
    empty_streak: int = 0
    image_name: str = ""

    def redis_mapping(self) -> dict[str, str]:
        return {
            "status": self.status,
            "has_person": "1" if self.has_person else "0",
            "has_object": "1" if self.has_object else "0",
            "suspect_duration": str(self.suspect_duration),
            "detected_at": self.detected_at,
            "object_only_since": self.object_only_since,
            "empty_streak": str(self.empty_streak),
            "floor": str(self.floor),
            "zone": self.zone,
            "camera_id": self.camera_id,
            # Transitional aliases for the existing frontend/API contract.
            "suspect_min": str(self.suspect_duration),
            "updated_at": self.detected_at,
        }

    def csv_row(self) -> dict[str, object]:
        return {
            "seat_id": self.seat_id,
            "floor": self.floor,
            "zone": self.zone,
            "camera_id": self.camera_id,
            "roi_x1": self.roi_x1,
            "roi_y1": self.roi_y1,
            "roi_x2": self.roi_x2,
            "roi_y2": self.roi_y2,
            "detected_at": self.detected_at,
            "has_person": 1 if self.has_person else 0,
            "has_object": 1 if self.has_object else 0,
            "status": self.status,
            "suspect_duration": self.suspect_duration,
            "image_name": self.image_name,
        }
