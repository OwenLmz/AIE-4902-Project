# Smart Campus Library Seat Control: Application

This application is the API, seat-mapping, and Streamlit dashboard part of an AIE-4902 team course project. The camera-processing and training code lives in [the vision module](../vision/).

```text
Image / video / RTSP → YOLO → seat regions → timed seat states
    → Redis / MySQL / CSV → FastAPI → Streamlit dashboard
```

## Try the offline demo

From the repository root, use Python 3.12 and run:

```bash
cd library-seat-control-mvp
python -m pip install -r requirements-api.txt
python -m src.main --mock
python -m streamlit run src/dashboard/app.py
```

Open [http://localhost:8501](http://localhost:8501). The dashboard defaults to local JSON when no data source is configured. If you already have a local `.env` file that selects a different source, set `DASHBOARD_DATA_SOURCE=json` first. The demonstration does not require camera access, model weights, MySQL, or Redis. The mock command refreshes files under `output/` and may carry forward elapsed time from previous runs. Tests use separate fixtures.

## What the application does

- **Inventory:** Maps detections to `seat_id` and a seat polygon. Produces the states `free`, `occupied`, `suspected`, and `unavailable`.
- **Student view:** Shows data freshness, current occupancy and capacity, free seats, summaries by floor and zone, a seat map, and occupancy history. The map keeps each `floor + zone + camera_id` coordinate system separate.
- **Administrator view:** Lists anomalous seats, locates them on the map, and displays evidence and summary metrics. This view is read-only. The FastAPI write endpoints are separate; the dashboard does not simulate administrator actions or show invented processing states.
- **Data sources:** The dashboard can read from FastAPI, CSV, or JSON. A shared loader validates and normalizes input. When a count, capacity, or forecast is unavailable, the application does not invent a replacement.
- **Integration:** FastAPI exposes REST endpoints. A Redis-backed WebSocket endpoint relays updates. The app's data service supports configured fallbacks when external services are unavailable.

See the [final data contract](docs/FINAL_DATA_CONTRACT.md) for API fields and the Redis, MySQL, and CSV formats. [INTEGRATION.md](INTEGRATION.md) preserves the earlier interface design; it is not the current contract.

## Run the API

Install the dependencies listed above. To connect your own MySQL and Redis instances, copy `.env.example` to `.env`, fill in your local configuration, and initialize MySQL with [the schema](library_schema_fixed.sql). Run:

```bash
python run_api.py
```

See [health](http://127.0.0.1:8000/health) and [interactive API docs](http://127.0.0.1:8000/docs). Set `DASHBOARD_DATA_SOURCE=api` before starting the dashboard to read from FastAPI. Set `DASHBOARD_DATA_SOURCE=csv` or `json` to use file-based input instead.

## Tests

```bash
python -m unittest discover -s tests
```

The [vision tests](../vision/tests/) are separate. The [final acceptance record](../FINAL_ACCEPTANCE.md) lists the checks performed for the course deliverable.

## Source layout

| Directory | Contents |
|---|---|
| `src/detection/` | YOLO and mock detection |
| `src/seat_mapping/` | Detection-to-seat mapping |
| `src/state_machine/` | Seat state transitions |
| `src/data/` | Example seat geometry and simulated entry-gate data |
| `src/api/` | FastAPI routes and MySQL, Redis, and CSV data services |
| `src/dashboard/` | Streamlit UI and data adapters |
| `tests/` | Unit tests and their independent fixtures |
| `docs/` | Final contract and historical development notes |

## Scope and privacy

This is a course prototype, not a production deployment. We tested with sample inputs, local video, and simulated entry-gate counts. We did not validate a live campus RTSP connection or production MySQL/Redis integration; authentication, load testing, and a production security audit are outside scope. Automated labels require human review before they can serve as formal ground truth.

The dashboard does not display camera frames, names, student IDs, card numbers, detection confidence, or raw polygon coordinates. Never commit actual surveillance recordings, personal records, model weights, credentials, private configuration, or real entry-gate logs. Use approved training material only.

Midterm deliverables: [frontend acceptance report](docs/frontend_acceptance_report.md), [evidence package](docs/midterm_evidence_package.md), and [Git safety checklist](docs/git_safety_checklist.md).
