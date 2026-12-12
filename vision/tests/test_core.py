from __future__ import annotations

import unittest
from datetime import datetime, timedelta
from tempfile import TemporaryDirectory
from pathlib import Path

from src.geometry import detection_overlaps_seat
from src.pipeline import CSV_FIELDS, filter_business_detections, write_csv
from src.state import build_seat_result, next_seat_state
from src.storage import RedisStorage, state_from_status_row
from src.types import Detection, SeatConfig, SeatRuntimeState
from scripts.evaluate_seat_states import metrics


class CoreLogicTest(unittest.TestCase):
    def setUp(self) -> None:
        self.seat = SeatConfig(
            seat_id="F3-A01",
            floor=3,
            zone="A",
            camera_id="CAM-3A",
            roi_x1=100,
            roi_y1=100,
            roi_x2=200,
            roi_y2=200,
            is_active=True,
        )

    def test_detection_center_inside_roi_matches(self) -> None:
        detection = Detection("person", 0.9, 120, 120, 180, 180)
        self.assertTrue(detection_overlaps_seat(detection, self.seat, 0.3))

    def test_detection_outside_roi_does_not_match(self) -> None:
        detection = Detection("person", 0.9, 220, 220, 280, 280)
        self.assertFalse(detection_overlaps_seat(detection, self.seat, 0.3))

    def test_business_filter_removes_irrelevant_and_low_confidence_detections(self) -> None:
        detections = [
            Detection("person", 0.29, 100, 100, 200, 200),
            Detection("backpack", 0.46, 100, 100, 200, 200),
            Detection("toilet", 0.88, 100, 100, 200, 200),
            Detection("bottle", 0.89, 100, 100, 200, 200),
        ]
        filtered = filter_business_detections(
            detections,
            {"person"},
            {"backpack", "bottle"},
            person_confidence=0.40,
            object_confidence=0.25,
        )
        self.assertEqual([item.class_name for item in filtered], ["backpack", "bottle"])

    def test_person_resets_suspect_duration(self) -> None:
        result = build_seat_result(self.seat, "2025-04-01 09:00:00", True, True, 30, 30, 20)
        self.assertEqual(result.status, "occupied")
        self.assertEqual(result.suspect_duration, 0)

    def test_object_without_person_becomes_suspected(self) -> None:
        result = build_seat_result(self.seat, "2025-04-01 09:00:00", False, True, 0, 30, 20)
        self.assertEqual(result.status, "suspected")
        self.assertEqual(result.suspect_duration, 30)

    def test_free_resets_suspect_duration(self) -> None:
        result = build_seat_result(self.seat, "2025-04-01 09:00:00", False, False, 30, 30, 20)
        self.assertEqual(result.status, "free")
        self.assertEqual(result.suspect_duration, 0)

    def test_real_elapsed_time_controls_suspect_duration(self) -> None:
        started = datetime(2026, 7, 11, 10, 0, 0)
        previous = SeatRuntimeState(status="occupied", object_only_since=started, last_detected_at=started)
        result, state = next_seat_state(
            self.seat,
            started + timedelta(minutes=21),
            False,
            True,
            previous,
            suspect_threshold_min=20,
            empty_confirmations=2,
        )
        self.assertEqual(result.status, "suspected")
        self.assertEqual(result.suspect_duration, 21)
        self.assertEqual(state.object_only_since, started)

    def test_duplicate_timestamp_does_not_add_duration(self) -> None:
        now = datetime(2026, 7, 11, 10, 0, 0)
        first, state = next_seat_state(self.seat, now, False, True, None, 20, 2)
        second, _ = next_seat_state(self.seat, now, False, True, state, 20, 2)
        self.assertEqual(first.suspect_duration, 0)
        self.assertEqual(second.suspect_duration, 0)

    def test_duplicate_empty_frame_does_not_increment_confirmation_streak(self) -> None:
        now = datetime(2026, 7, 11, 10, 0, 0)
        previous = SeatRuntimeState(status="occupied", empty_streak=1, last_detected_at=now)
        result, state = next_seat_state(self.seat, now, False, False, previous, 20, 2)
        self.assertEqual(result.status, "occupied")
        self.assertEqual(state.empty_streak, 1)

    def test_empty_requires_two_frames_after_occupied(self) -> None:
        now = datetime(2026, 7, 11, 10, 0, 0)
        previous = SeatRuntimeState(status="occupied", last_detected_at=now)
        first, state = next_seat_state(self.seat, now + timedelta(seconds=30), False, False, previous, 20, 2)
        second, _ = next_seat_state(self.seat, now + timedelta(seconds=60), False, False, state, 20, 2)
        self.assertEqual(first.status, "occupied")
        self.assertEqual(second.status, "free")

    def test_redis_mapping_contains_new_and_legacy_fields(self) -> None:
        result = build_seat_result(self.seat, "2026-07-11 10:00:00", False, True, 30, 30, 20)
        mapping = result.redis_mapping()
        self.assertEqual(mapping["suspect_duration"], mapping["suspect_min"])
        self.assertEqual(mapping["detected_at"], mapping["updated_at"])
        self.assertEqual(mapping["camera_id"], "CAM-3A")

    def test_csv_uses_final_interface(self) -> None:
        result = build_seat_result(self.seat, "2026-07-11 10:00:00", True, True, 0, 30, 20)
        with TemporaryDirectory() as directory:
            path = write_csv([result], directory)
            header = Path(path).read_text(encoding="utf-8-sig").splitlines()[0].split(",")
        self.assertEqual(header, CSV_FIELDS)

    def test_seat_state_metrics(self) -> None:
        result = metrics(
            ["free", "occupied", "suspected", "suspected"],
            ["free", "occupied", "free", "suspected"],
        )
        self.assertEqual(result["accuracy"], 0.75)
        self.assertGreater(result["macro_f1"], 0.7)
        self.assertEqual(result["confusion_matrix"]["suspected"]["free"], 1)

    def test_legacy_redis_duration_reconstructs_start_time(self) -> None:
        class FakeRedis:
            def hgetall(self, key):
                return {
                    "status": "suspected",
                    "suspect_min": "25",
                    "updated_at": "2026-07-11 10:25:00",
                }

        storage = RedisStorage({"host": "unused", "port": 6379}, ttl_sec=120)
        storage._client = FakeRedis()
        state = storage.get_state("F3-A01")
        self.assertEqual(state.object_only_since, datetime(2026, 7, 11, 10, 0, 0))

    def test_mysql_status_row_restores_object_only_start(self) -> None:
        state = state_from_status_row({
            "status": "suspected",
            "has_person": 0,
            "has_object": 1,
            "suspect_duration": 25,
            "detected_at": "2026-07-11 10:25:00",
        })
        self.assertEqual(state.object_only_since, datetime(2026, 7, 11, 10, 0, 0))
        self.assertEqual(state.last_detected_at, datetime(2026, 7, 11, 10, 25, 0))


if __name__ == "__main__":
    unittest.main()
