from __future__ import annotations

import asyncio
import json
import os
from typing import Literal

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from src.api.service import DataService


class AdminAction(BaseModel):
    seat_id: str = Field(min_length=1, max_length=20)
    action: Literal["release", "keep", "hold", "false_alarm"]
    admin_id: int = Field(gt=0)
    note: str | None = Field(default=None, max_length=200)


class AppealCreate(BaseModel):
    seat_id: str = Field(min_length=1, max_length=20)
    submitted_by: int = Field(gt=0)
    issue_type: Literal["false_alarm", "real_squatter", "other"]
    description: str | None = None


class AppealHandle(BaseModel):
    handled_by: int = Field(gt=0)
    result: Literal["confirmed", "normal_use", "false_alarm", "no_action"]
    note: str | None = None


def create_app(service: DataService | None = None) -> FastAPI:
    data = service or DataService()
    app = FastAPI(title="Smart Campus Seat API", version="1.0.0")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[origin.strip() for origin in os.getenv("CORS_ORIGINS", "http://localhost:8501").split(",")],
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.get("/health")
    def health():
        return data.health()

    @app.get("/api/floor/{floor_id}/seats")
    def floor_seats(floor_id: int):
        seats, source, warnings = data.get_seats(floor_id)
        if source == "unavailable":
            raise HTTPException(status_code=503, detail={"code": "seat_data_unavailable", "warnings": warnings})
        return {"seats": seats, "data_source": source, "warnings": warnings}

    @app.get("/api/crowding")
    def crowding():
        crowd, source, warnings = data.get_crowding()
        if not crowd:
            raise HTTPException(status_code=503, detail={"code": "crowd_data_unavailable", "warnings": warnings})
        return {**crowd, "data_source": source, "warnings": warnings}

    @app.get("/api/suspects")
    def suspects():
        seats, source, warnings = data.get_seats()
        if source == "unavailable":
            raise HTTPException(status_code=503, detail={"code": "seat_data_unavailable", "warnings": warnings})
        rows = sorted(
            (seat for seat in seats if seat["status"] == "suspected"),
            key=lambda seat: seat["suspect_duration"],
            reverse=True,
        )
        return {"seats": rows, "data_source": source, "warnings": warnings}

    @app.post("/api/admin/action")
    def admin_action(payload: AdminAction):
        try:
            return data.create_admin_action(payload.model_dump())
        except ValueError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc

    @app.post("/api/appeal")
    def create_appeal(payload: AppealCreate):
        return data.create_appeal(payload.model_dump())

    @app.post("/api/appeal/{appeal_id}/handle")
    def handle_appeal(appeal_id: int, payload: AppealHandle):
        try:
            return data.handle_appeal(appeal_id, payload.model_dump())
        except ValueError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc

    @app.websocket("/ws/seats")
    async def seat_updates(websocket: WebSocket):
        await websocket.accept()
        pubsub = None
        client = None
        try:
            import redis.asyncio as async_redis

            client = async_redis.Redis(
                host=os.getenv("REDIS_HOST", "localhost"),
                port=int(os.getenv("REDIS_PORT", "6379")),
                db=int(os.getenv("REDIS_DB", "0")),
                password=os.getenv("REDIS_PASSWORD") or None,
                decode_responses=True,
            )
            pubsub = client.pubsub()
            await pubsub.subscribe("seat_updates")
            while True:
                message = await pubsub.get_message(ignore_subscribe_messages=True, timeout=1.0)
                if message and message.get("data"):
                    await websocket.send_json(json.loads(message["data"]))
                else:
                    await asyncio.sleep(0.1)
        except WebSocketDisconnect:
            pass
        except Exception as exc:
            try:
                await websocket.send_json({"type": "service_status", "status": "degraded", "detail": type(exc).__name__})
            except Exception:
                pass
        finally:
            if pubsub is not None:
                await pubsub.close()
            if client is not None:
                await client.aclose()

    return app


app = create_app()
