from __future__ import annotations

import unittest

from fastapi.testclient import TestClient

from src.api.app import create_app


class FakeService:
    def health(self):
        return {"status": "ok", "checks": {"redis": "ok", "mysql": "ok"}}

    def get_seats(self, floor=None):
        seats = [
            {
                "seat_id": "F3-A01",
                "floor": 3,
                "zone": "A",
                "camera_id": "CAM-3A",
                "roi_x1": 10,
                "roi_y1": 20,
                "roi_x2": 100,
                "roi_y2": 120,
                "has_person": False,
                "has_object": True,
                "status": "suspected",
                "suspect_duration": 25,
                "detected_at": "2026-07-11 10:00:00",
            }
        ]
        if floor is not None:
            seats = [seat for seat in seats if seat["floor"] == floor]
        return seats, "redis+mysql", []

    def get_crowding(self):
        return {
            "recorded_at": "2026-07-11 10:00:00",
            "total_in_library": 171,
            "capacity": 220,
            "crowding_level": "high",
            "history": [],
            "forecast_30m": None,
        }, "mysql", []

    def create_admin_action(self, payload):
        return {"success": True, "seat_id": payload["seat_id"], "new_status": "free"}

    def create_appeal(self, payload):
        return {"success": True, "appeal_id": 42, "message": "appeal_submitted"}

    def handle_appeal(self, appeal_id, payload):
        return {"success": True, "appeal_id": appeal_id, "result": payload["result"]}


class UnavailableService(FakeService):
    def get_seats(self, floor=None):
        return [], "unavailable", ["mysql_unavailable:RuntimeError", "seat_data_missing"]


class ApiTest(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(create_app(FakeService()))

    def test_health(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "ok")

    def test_floor_seats_are_merged(self):
        response = self.client.get("/api/floor/3/seats")
        self.assertEqual(response.status_code, 200)
        seat = response.json()["seats"][0]
        self.assertEqual(seat["camera_id"], "CAM-3A")
        self.assertEqual(seat["suspect_duration"], 25)

    def test_crowding_contains_capacity(self):
        response = self.client.get("/api/crowding")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["capacity"], 220)

    def test_admin_and_appeal_endpoints(self):
        action = self.client.post("/api/admin/action", json={"seat_id": "F3-A01", "action": "release", "admin_id": 1})
        appeal = self.client.post("/api/appeal", json={"seat_id": "F3-A01", "submitted_by": 1, "issue_type": "false_alarm"})
        handled = self.client.post("/api/appeal/42/handle", json={"handled_by": 1, "result": "false_alarm"})
        self.assertTrue(action.json()["success"])
        self.assertEqual(appeal.json()["appeal_id"], 42)
        self.assertEqual(handled.json()["result"], "false_alarm")

    def test_floor_returns_503_when_all_seat_sources_fail(self):
        response = TestClient(create_app(UnavailableService())).get("/api/floor/3/seats")
        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.json()["detail"]["code"], "seat_data_unavailable")


if __name__ == "__main__":
    unittest.main()
