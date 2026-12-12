# Final Data Contract

This document is the authoritative final interface. Older module notes remain for midterm history.

## Seat CSV

`../vision/outputs/latest_seat_status.csv` contains exactly one latest row per seat:

```text
seat_id,floor,zone,camera_id,roi_x1,roi_y1,roi_x2,roi_y2,detected_at,has_person,has_object,status,suspect_duration,image_name
```

Algorithm output `status` is one of `free`, `occupied`, `suspected`, or `unavailable`. The API may return `unknown` when a configured active seat has no measurement yet; it never invents `free`. Boolean fields are `0` or `1`. Timestamps use `YYYY-MM-DD HH:MM:SS`.

## Redis

Each seat is stored as hash `seat:{seat_id}` with TTL 120 seconds:

```json
{
  "status": "suspected",
  "has_person": "0",
  "has_object": "1",
  "suspect_duration": "25",
  "detected_at": "2026-07-11 10:25:00",
  "object_only_since": "2026-07-11 10:00:00",
  "floor": "3",
  "zone": "A",
  "camera_id": "CAM-3A"
}
```

During the transition, `suspect_min` mirrors `suspect_duration` and `updated_at` mirrors `detected_at`.

## Detection diagnostics

- `outputs/latest_detections.json` contains only business classes that pass the configured class-specific thresholds.
- `outputs/latest_raw_detections.json` contains all raw YOLO detections for debugging.
- Annotated images and videos use the filtered business detections, so irrelevant COCO classes never affect or appear in the seat-status presentation.

After each update the algorithm publishes this payload on Redis channel `seat_updates`:

```json
{"type": "seat_update", "data": [{"seat_id": "F3-A01", "status": "suspected"}]}
```

## MySQL

- `seat_config` owns camera IDs and ROI coordinates.
- `seat_status_log` owns historical image-algorithm results.
- `gate_log.capacity` is required; use `migrations/001_add_gate_capacity.sql` only for databases created from the old schema.
- API queries join the latest `seat_status_log` row to `seat_config` by `seat_id`.

## API

`GET /api/floor/3/seats` returns:

```json
{
  "seats": [
    {
      "seat_id": "F3-A01",
      "floor": 3,
      "zone": "A",
      "camera_id": "CAM-3A",
      "roi_x1": 120,
      "roi_y1": 80,
      "roi_x2": 280,
      "roi_y2": 200,
      "has_person": false,
      "has_object": true,
      "status": "suspected",
      "suspect_duration": 25,
      "detected_at": "2026-07-11 10:25:00"
    }
  ],
  "data_source": "redis+mysql",
  "warnings": []
}
```

`GET /api/crowding` returns `recorded_at`, `total_in_library`, `capacity`, `crowding_level`, `history`, and `forecast_30m`.

`WS /ws/seats` forwards Redis `seat_updates` messages. API failures return explicit 4xx/5xx responses; the UI must not invent fallback values.
