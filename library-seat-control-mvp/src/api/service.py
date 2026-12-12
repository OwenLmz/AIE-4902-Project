from __future__ import annotations

import csv
import json
import os
from datetime import datetime
from pathlib import Path
from typing import Any


PROJECT_ROOT = Path(__file__).resolve().parents[2]


def _to_int(value: Any, default: int = 0) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def _to_bool(value: Any) -> bool:
    return value in (True, 1, "1", "true", "True", "TRUE")


def _timestamp(value: Any) -> datetime:
    try:
        return datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except (TypeError, ValueError):
        return datetime.min


class DataService:
    def __init__(self, base_dir: Path | None = None) -> None:
        self.base_dir = base_dir or PROJECT_ROOT
        self.redis_client = None

    def _mysql(self):
        import pymysql

        return pymysql.connect(
            host=os.getenv("MYSQL_HOST", "localhost"),
            port=_to_int(os.getenv("MYSQL_PORT"), 3306),
            user=os.getenv("MYSQL_USER", "root"),
            password=os.getenv("MYSQL_PASSWORD", ""),
            database=os.getenv("MYSQL_DATABASE", "smart_campus"),
            charset="utf8mb4",
            cursorclass=pymysql.cursors.DictCursor,
            connect_timeout=3,
        )

    def _redis(self):
        if self.redis_client is None:
            import redis

            self.redis_client = redis.Redis(
                host=os.getenv("REDIS_HOST", "localhost"),
                port=_to_int(os.getenv("REDIS_PORT"), 6379),
                db=_to_int(os.getenv("REDIS_DB"), 0),
                password=os.getenv("REDIS_PASSWORD") or None,
                decode_responses=True,
                socket_connect_timeout=2,
            )
            self.redis_client.ping()
        return self.redis_client

    def _mysql_seats(self, floor: int | None = None) -> list[dict[str, Any]]:
        sql = """
            SELECT sc.seat_id, sc.floor, sc.zone, sc.camera_id,
                   sc.roi_x1, sc.roi_y1, sc.roi_x2, sc.roi_y2, sc.is_active,
                   sl.detected_at, sl.has_person, sl.has_object, sl.status, sl.suspect_duration
            FROM seat_config sc
            LEFT JOIN seat_status_log sl
              ON sl.id = (SELECT MAX(s2.id) FROM seat_status_log s2 WHERE s2.seat_id = sc.seat_id)
        """
        params: tuple[Any, ...] = ()
        if floor is not None:
            sql += " WHERE sc.floor = %s"
            params = (floor,)
        sql += " ORDER BY sc.seat_id"
        with self._mysql() as connection:
            with connection.cursor() as cursor:
                cursor.execute(sql, params)
                return list(cursor.fetchall())

    def _layout_fallback(self) -> dict[str, dict[str, Any]]:
        path = self.base_dir / "src" / "data" / "seats.json"
        if not path.exists():
            return {}
        rows = json.loads(path.read_text(encoding="utf-8-sig"))
        output = {}
        for row in rows if isinstance(rows, list) else []:
            polygon = row.get("polygon") or []
            xs = [point[0] for point in polygon if len(point) >= 2]
            ys = [point[1] for point in polygon if len(point) >= 2]
            normalized = dict(row)
            if xs and ys:
                normalized.update({"roi_x1": min(xs), "roi_y1": min(ys), "roi_x2": max(xs), "roi_y2": max(ys)})
            output[str(row.get("seat_id"))] = normalized
        return output

    def _csv_seats(self, floor: int | None = None) -> list[dict[str, Any]]:
        path = Path(os.getenv("SEAT_STATUS_CSV", self.base_dir.parent / "vision" / "outputs" / "latest_seat_status.csv"))
        if not path.exists():
            return []
        layout = self._layout_fallback()
        latest: dict[str, dict[str, Any]] = {}
        with path.open("r", encoding="utf-8-sig", newline="") as handle:
            for row in csv.DictReader(handle):
                seat_id = row.get("seat_id")
                if not seat_id:
                    continue
                if floor is not None and _to_int(row.get("floor"), -1) != floor:
                    continue
                merged = {**layout.get(seat_id, {}), **row}
                if seat_id not in latest or _timestamp(row.get("detected_at")) >= _timestamp(latest[seat_id].get("detected_at")):
                    latest[seat_id] = merged
        return list(latest.values())

    def _redis_overlay(self, rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
        client = self._redis()
        output = []
        for row in rows:
            live = client.hgetall(f"seat:{row['seat_id']}")
            merged = dict(row)
            if live:
                merged.update({
                    "status": live.get("status"),
                    "has_person": live.get("has_person"),
                    "has_object": live.get("has_object"),
                    "suspect_duration": live.get("suspect_duration") or live.get("suspect_min"),
                    "detected_at": live.get("detected_at") or live.get("updated_at"),
                    "object_only_since": live.get("object_only_since"),
                })
            output.append(merged)
        return output

    def get_seats(self, floor: int | None = None) -> tuple[list[dict[str, Any]], str, list[str]]:
        warnings: list[str] = []
        source = "mysql"
        try:
            rows = self._mysql_seats(floor)
        except Exception as exc:
            warnings.append(f"mysql_unavailable:{type(exc).__name__}")
            rows = self._csv_seats(floor)
            source = "csv"
        if not rows and source == "csv":
            warnings.append("seat_data_missing")
            source = "unavailable"
        else:
            try:
                rows = self._redis_overlay(rows)
                source = f"redis+{source}"
            except Exception as exc:
                warnings.append(f"redis_unavailable:{type(exc).__name__}")

        normalized = []
        for row in rows:
            active = _to_bool(row.get("is_active", 1))
            raw_status = row.get("status")
            status = "unavailable" if not active else (str(raw_status).lower() if raw_status else "unknown")
            normalized.append({
                "seat_id": str(row.get("seat_id", "")),
                "floor": _to_int(row.get("floor")),
                "zone": str(row.get("zone", "")),
                "camera_id": row.get("camera_id"),
                "roi_x1": _to_int(row.get("roi_x1")),
                "roi_y1": _to_int(row.get("roi_y1")),
                "roi_x2": _to_int(row.get("roi_x2")),
                "roi_y2": _to_int(row.get("roi_y2")),
                "has_person": _to_bool(row.get("has_person")),
                "has_object": _to_bool(row.get("has_object")),
                "status": status,
                "suspect_duration": _to_int(row.get("suspect_duration", row.get("suspect_min"))),
                "detected_at": str(row.get("detected_at") or row.get("updated_at") or ""),
            })
        return normalized, source, warnings

    def get_crowding(self) -> tuple[dict[str, Any], str, list[str]]:
        warnings: list[str] = []
        capacity_default = _to_int(os.getenv("LIBRARY_CAPACITY"), 220)
        try:
            with self._mysql() as connection:
                with connection.cursor() as cursor:
                    cursor.execute("SELECT * FROM gate_log ORDER BY recorded_at DESC LIMIT 288")
                    history = list(cursor.fetchall())
                    row = history[0] if history else {}
            history.reverse()
            return {
                "recorded_at": str(row.get("recorded_at") or ""),
                "total_in_library": _to_int(row.get("total_in_library")),
                "capacity": _to_int(row.get("capacity"), capacity_default),
                "crowding_level": str(row.get("crowding_level") or "low"),
                "history": [
                    {
                        "recorded_at": str(item.get("recorded_at") or ""),
                        "total_in_library": _to_int(item.get("total_in_library")),
                        "capacity": _to_int(item.get("capacity"), capacity_default),
                        "crowding_level": str(item.get("crowding_level") or "low"),
                    }
                    for item in history
                ],
                "forecast_30m": None,
            }, "mysql", warnings
        except Exception as exc:
            warnings.append(f"mysql_unavailable:{type(exc).__name__}")

        path = Path(os.getenv("GATE_LOG_CSV", self.base_dir.parent / "data-engineering" / "data-generator" / "output" / "gate_log_simulation.csv"))
        if not path.exists():
            return {}, "unavailable", warnings + ["crowd_data_missing"]
        with path.open("r", encoding="utf-8-sig", newline="") as handle:
            rows = list(csv.DictReader(handle))
        latest = max(rows, key=lambda row: _timestamp(row.get("recorded_at"))) if rows else {}
        return {
            "recorded_at": latest.get("recorded_at"),
            "total_in_library": _to_int(latest.get("total_in_library")),
            "capacity": _to_int(latest.get("capacity"), capacity_default),
            "crowding_level": latest.get("crowding_level") or "low",
            "history": rows,
            "forecast_30m": None,
        }, "csv", warnings

    def create_admin_action(self, payload: dict[str, Any]) -> dict[str, Any]:
        action = payload["action"]
        status_map = {"release": "free", "keep": "occupied", "hold": "suspected", "false_alarm": "occupied"}
        seats, _, _ = self.get_seats()
        current = next((seat for seat in seats if seat["seat_id"] == payload["seat_id"]), None)
        if current is None:
            raise ValueError("seat_not_found")
        with self._mysql() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    "INSERT INTO admin_action_log (seat_id, action, admin_id, note, suspect_min_at_action) VALUES (%s,%s,%s,%s,%s)",
                    (payload["seat_id"], action, payload["admin_id"], payload.get("note"), current["suspect_duration"]),
                )
                new_status = status_map[action]
                has_person = current["has_person"] if action in {"keep", "hold", "false_alarm"} else False
                has_object = current["has_object"] if action in {"keep", "hold", "false_alarm"} else False
                cursor.execute(
                    """
                    INSERT INTO seat_status_log
                        (seat_id, floor, zone, detected_at, has_person, has_object, status, suspect_duration)
                    VALUES (%s,%s,%s,NOW(),%s,%s,%s,%s)
                    """,
                    (
                        payload["seat_id"], current["floor"], current["zone"], int(has_person), int(has_object),
                        new_status, current["suspect_duration"] if new_status == "suspected" else 0,
                    ),
                )
            connection.commit()
        try:
            detected_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            suspect_duration = current["suspect_duration"] if status_map[action] == "suspected" else 0
            redis_mapping = {
                "status": status_map[action],
                "has_person": str(int(has_person)),
                "has_object": str(int(has_object)),
                "suspect_duration": str(suspect_duration),
                "suspect_min": str(suspect_duration),
                "detected_at": detected_at,
                "updated_at": detected_at,
                "floor": str(current["floor"]),
                "zone": str(current["zone"]),
                "camera_id": str(current.get("camera_id") or ""),
            }
            if action == "release":
                redis_mapping.update({"has_person": "0", "has_object": "0", "object_only_since": ""})
            elif action in {"keep", "false_alarm"}:
                redis_mapping["object_only_since"] = ""
            client = self._redis()
            key = f"seat:{payload['seat_id']}"
            client.hset(key, mapping=redis_mapping)
            client.expire(key, _to_int(os.getenv("REDIS_TTL_SEC"), 120))
            client.publish(
                "seat_updates",
                json.dumps({"type": "seat_update", "data": [{"seat_id": payload["seat_id"], **redis_mapping}]}),
            )
        except Exception:
            pass
        return {"success": True, "seat_id": payload["seat_id"], "new_status": status_map[action]}

    def create_appeal(self, payload: dict[str, Any]) -> dict[str, Any]:
        with self._mysql() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    "INSERT INTO appeal (seat_id, submitted_by, issue_type, description) VALUES (%s,%s,%s,%s)",
                    (payload["seat_id"], payload["submitted_by"], payload["issue_type"], payload.get("description")),
                )
                appeal_id = cursor.lastrowid
            connection.commit()
        return {"success": True, "appeal_id": appeal_id, "message": "appeal_submitted"}

    def handle_appeal(self, appeal_id: int, payload: dict[str, Any]) -> dict[str, Any]:
        with self._mysql() as connection:
            with connection.cursor() as cursor:
                affected = cursor.execute(
                    "UPDATE appeal SET status='resolved', result=%s, handled_by=%s, handled_at=NOW() WHERE id=%s",
                    (payload["result"], payload["handled_by"], appeal_id),
                )
            connection.commit()
        if not affected:
            raise ValueError("appeal_not_found")
        return {"success": True, "appeal_id": appeal_id, "result": payload["result"]}

    def health(self) -> dict[str, Any]:
        checks = {}
        try:
            self._redis().ping()
            checks["redis"] = "ok"
        except Exception as exc:
            checks["redis"] = f"error:{type(exc).__name__}"
        try:
            with self._mysql() as connection:
                connection.ping()
            checks["mysql"] = "ok"
        except Exception as exc:
            checks["mysql"] = f"error:{type(exc).__name__}"
        return {"status": "ok" if all(value == "ok" for value in checks.values()) else "degraded", "checks": checks}
