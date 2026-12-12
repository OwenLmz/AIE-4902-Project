# Smart Campus Library Seat Management System: Prototype Requirements

> Historical prototype requirements. The final implementation adds capabilities beyond this scope; see the [application README](../README.md).

## Goal

Build an end-to-end prototype that processes an image, maps YOLO detections to seats, computes seat states, and shows them in the dashboard.

## Scope

- Given an image, return JSON detections for people, backpacks, laptops, books, bottles, and cups.
- Map detection boxes to seats using `seat_id` and the seat polygon.
- Return four seat statuses: `FREE`, `OCCUPIED`, `POSSIBLY_OCCUPIED`, and `SUSPICIOUS`.
- Mark a seat `SUSPICIOUS` after at least 20 minutes with belongings but no person present.
- Use simulated entry-gate CSV data to compute the occupancy level: `low`, `medium`, or `high`.
- Refresh the Streamlit dashboard every five seconds.

## Outside scope for this version

- Model training
- Database or Redis integration, permissions, and microservices
- Production deployment or concurrency testing

## Acceptance criteria

- `python -m src.main --mock` runs successfully.
- It generates `output/detections.json`, `output/mapped_seats.json`, `output/seat_status.json`, and `output/crowd_status.json`.
- `streamlit run src/dashboard/app.py` displays seat status and occupancy.
