from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.api.service import DataService


class ApiServiceFallbackTest(unittest.TestCase):
    def test_missing_mysql_and_csv_is_explicitly_unavailable(self):
        with tempfile.TemporaryDirectory() as directory:
            service = DataService(Path(directory))
            missing = Path(directory) / "missing.csv"
            with patch.dict("os.environ", {"SEAT_STATUS_CSV": str(missing)}), patch.object(
                service, "_mysql_seats", side_effect=RuntimeError("offline")
            ):
                seats, source, warnings = service.get_seats(3)

        self.assertEqual(seats, [])
        self.assertEqual(source, "unavailable")
        self.assertIn("seat_data_missing", warnings)

    def test_health_is_degraded_when_only_redis_is_available(self):
        class FakeRedis:
            def ping(self):
                return True

        service = DataService()
        with patch.object(service, "_redis", return_value=FakeRedis()), patch.object(
            service, "_mysql", side_effect=RuntimeError("offline")
        ):
            health = service.health()

        self.assertEqual(health["status"], "degraded")
        self.assertEqual(health["checks"]["redis"], "ok")

    def test_missing_status_log_is_not_invented_as_free(self):
        service = DataService()
        row = {
            "seat_id": "F3-A01",
            "floor": 3,
            "zone": "A",
            "camera_id": "CAM-3A",
            "roi_x1": 10,
            "roi_y1": 20,
            "roi_x2": 110,
            "roi_y2": 120,
            "is_active": 1,
            "status": None,
        }
        with patch.object(service, "_mysql_seats", return_value=[row]), patch.object(
            service, "_redis_overlay", side_effect=RuntimeError("offline")
        ):
            seats, source, warnings = service.get_seats(3)

        self.assertEqual(seats[0]["status"], "unknown")
        self.assertEqual(source, "mysql")
        self.assertIn("redis_unavailable:RuntimeError", warnings)

    def test_csv_fallback_preserves_final_seat_fields(self):
        with tempfile.TemporaryDirectory() as directory:
            csv_path = Path(directory) / "latest.csv"
            csv_path.write_text(
                "seat_id,floor,zone,camera_id,roi_x1,roi_y1,roi_x2,roi_y2,detected_at,has_person,has_object,status,suspect_duration,image_name\n"
                "F3-A01,3,A,CAM-3A,10,20,110,120,2026-07-11 10:00:00,0,1,suspected,25,frame.jpg\n",
                encoding="utf-8",
            )
            service = DataService(Path(directory))
            with patch.dict("os.environ", {"SEAT_STATUS_CSV": str(csv_path)}), patch.object(
                service, "_mysql_seats", side_effect=RuntimeError("offline")
            ), patch.object(service, "_redis_overlay", side_effect=RuntimeError("offline")):
                seats, source, warnings = service.get_seats(3)

        self.assertEqual(source, "csv")
        self.assertEqual(seats[0]["camera_id"], "CAM-3A")
        self.assertEqual(seats[0]["suspect_duration"], 25)
        self.assertIn("mysql_unavailable:RuntimeError", warnings)
        self.assertIn("redis_unavailable:RuntimeError", warnings)

    def test_gate_csv_fallback_contains_capacity_and_history(self):
        with tempfile.TemporaryDirectory() as directory:
            csv_path = Path(directory) / "gate.csv"
            csv_path.write_text(
                "recorded_at,total_in_library,capacity,crowding_level\n"
                "2026-07-11 09:30:00,150,220,medium\n"
                "2026-07-11 10:00:00,171,220,high\n",
                encoding="utf-8",
            )
            service = DataService(Path(directory))
            with patch.dict("os.environ", {"GATE_LOG_CSV": str(csv_path)}), patch.object(
                service, "_mysql", side_effect=RuntimeError("offline")
            ):
                crowd, source, warnings = service.get_crowding()

        self.assertEqual(source, "csv")
        self.assertEqual(crowd["total_in_library"], 171)
        self.assertEqual(crowd["capacity"], 220)
        self.assertEqual(len(crowd["history"]), 2)
        self.assertIn("mysql_unavailable:RuntimeError", warnings)


if __name__ == "__main__":
    unittest.main()
