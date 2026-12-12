from __future__ import annotations

import json
from datetime import timedelta
from typing import Any

from .types import SeatConfig, SeatResult, SeatRuntimeState, parse_datetime


class StorageError(RuntimeError):
    pass


def state_from_status_row(row: dict[str, Any]) -> SeatRuntimeState:
    detected_at = parse_datetime(row.get("detected_at"))
    try:
        suspect_duration = int(row.get("suspect_duration") or 0)
    except (TypeError, ValueError):
        suspect_duration = 0
    object_only_since = None
    if detected_at and bool(row.get("has_object")) and not bool(row.get("has_person")):
        object_only_since = detected_at - timedelta(minutes=suspect_duration)
    return SeatRuntimeState(
        status=str(row.get("status") or "free"),
        object_only_since=object_only_since,
        empty_streak=0,
        last_detected_at=detected_at,
    )


class MySQLStorage:
    def __init__(self, config: dict[str, Any]) -> None:
        self.config = config

    def _connect(self):
        try:
            import pymysql
        except ImportError as exc:
            raise StorageError("Missing dependency pymysql. Run setup.ps1 first.") from exc
        return pymysql.connect(
            host=self.config["host"],
            port=int(self.config["port"]),
            user=self.config["user"],
            password=self.config.get("password", ""),
            database=self.config["database"],
            charset=self.config.get("charset", "utf8mb4"),
            cursorclass=pymysql.cursors.DictCursor,
            connect_timeout=int(self.config.get("connect_timeout", 5)),
        )

    def fetch_seats(self, camera_id: str | None = None) -> list[SeatConfig]:
        sql = """
            SELECT seat_id, floor, zone, camera_id, roi_x1, roi_y1, roi_x2, roi_y2, is_active
            FROM seat_config
        """
        params: tuple[object, ...] = ()
        if camera_id:
            sql += " WHERE camera_id = %s"
            params = (camera_id,)
        sql += " ORDER BY seat_id"
        with self._connect() as conn:
            with conn.cursor() as cursor:
                cursor.execute(sql, params)
                rows = cursor.fetchall()
        return [
            SeatConfig(
                seat_id=str(row["seat_id"]),
                floor=int(row["floor"]),
                zone=str(row["zone"]),
                camera_id=str(row["camera_id"]),
                roi_x1=int(row["roi_x1"]),
                roi_y1=int(row["roi_y1"]),
                roi_x2=int(row["roi_x2"]),
                roi_y2=int(row["roi_y2"]),
                is_active=bool(row["is_active"]),
            )
            for row in rows
        ]

    def write_status_log(self, results: list[SeatResult]) -> None:
        if not results:
            return
        sql = """
            INSERT INTO seat_status_log
                (seat_id, floor, zone, detected_at, has_person, has_object, status, suspect_duration)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """
        rows = [
            (
                result.seat_id,
                result.floor,
                result.zone,
                result.detected_at,
                int(result.has_person),
                int(result.has_object),
                result.status,
                result.suspect_duration,
            )
            for result in results
        ]
        with self._connect() as conn:
            with conn.cursor() as cursor:
                cursor.executemany(sql, rows)
            conn.commit()

    def get_states(self, seat_ids: list[str]) -> dict[str, SeatRuntimeState]:
        if not seat_ids:
            return {}
        placeholders = ",".join(["%s"] * len(seat_ids))
        sql = f"""
            SELECT sl.seat_id, sl.detected_at, sl.has_person, sl.has_object,
                   sl.status, sl.suspect_duration
            FROM seat_status_log sl
            INNER JOIN (
                SELECT seat_id, MAX(id) AS latest_id
                FROM seat_status_log
                WHERE seat_id IN ({placeholders})
                GROUP BY seat_id
            ) latest ON latest.latest_id = sl.id
        """
        with self._connect() as conn:
            with conn.cursor() as cursor:
                cursor.execute(sql, tuple(seat_ids))
                rows = cursor.fetchall()
        return {str(row["seat_id"]): state_from_status_row(row) for row in rows}


class RedisStorage:
    def __init__(self, config: dict[str, Any], ttl_sec: int) -> None:
        self.config = config
        self.ttl_sec = ttl_sec
        self._client = None

    def _connect(self):
        if self._client is not None:
            return self._client
        try:
            import redis
        except ImportError as exc:
            raise StorageError("Missing dependency redis. Run setup.ps1 first.") from exc
        self._client = redis.Redis(
            host=self.config["host"],
            port=int(self.config["port"]),
            db=int(self.config.get("db", 0)),
            password=self.config.get("password") or None,
            decode_responses=bool(self.config.get("decode_responses", True)),
            socket_connect_timeout=float(self.config.get("connect_timeout", 3)),
        )
        self._client.ping()
        return self._client

    def get_state(self, seat_id: str) -> SeatRuntimeState:
        try:
            mapping = self._connect().hgetall(f"seat:{seat_id}")
        except Exception as exc:
            raise StorageError(f"Failed to read Redis state for {seat_id}: {exc}") from exc
        last_detected_at = parse_datetime(mapping.get("detected_at") or mapping.get("updated_at"))
        object_only_since = parse_datetime(mapping.get("object_only_since"))
        try:
            suspect_duration = int(mapping.get("suspect_duration") or mapping.get("suspect_min") or 0)
        except (TypeError, ValueError):
            suspect_duration = 0
        if object_only_since is None and last_detected_at and suspect_duration > 0:
            object_only_since = last_detected_at - timedelta(minutes=suspect_duration)
        return SeatRuntimeState(
            status=mapping.get("status", "free"),
            object_only_since=object_only_since,
            empty_streak=int(mapping.get("empty_streak") or 0),
            last_detected_at=last_detected_at,
        )

    def get_suspect_min(self, seat_id: str) -> int:
        mapping = self._connect().hmget(f"seat:{seat_id}", "suspect_duration", "suspect_min")
        try:
            return int(mapping[0] or mapping[1] or 0)
        except (TypeError, ValueError):
            return 0

    def write_results(self, results: list[SeatResult]) -> None:
        if not results:
            return
        try:
            client = self._connect()
            pipe = client.pipeline()
            for result in results:
                key = f"seat:{result.seat_id}"
                pipe.hset(key, mapping=result.redis_mapping())
                pipe.expire(key, self.ttl_sec)
            payload = {"type": "seat_update", "data": [result.csv_row() for result in results]}
            pipe.publish("seat_updates", json.dumps(payload, ensure_ascii=False))
            pipe.execute()
        except Exception as exc:
            raise StorageError(f"Failed to write Redis seat results: {exc}") from exc


def seats_from_fallback(config: dict[str, Any]) -> list[SeatConfig]:
    return [
        SeatConfig(
            seat_id=str(row["seat_id"]),
            floor=int(row["floor"]),
            zone=str(row["zone"]),
            camera_id=str(row["camera_id"]),
            roi_x1=int(row["roi_x1"]),
            roi_y1=int(row["roi_y1"]),
            roi_x2=int(row["roi_x2"]),
            roi_y2=int(row["roi_y2"]),
            is_active=bool(int(row.get("is_active", 1))),
        )
        for row in config.get("fallback_seats", [])
    ]
