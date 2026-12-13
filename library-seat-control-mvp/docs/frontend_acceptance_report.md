# Dashboard acceptance report

> Historical midterm review · 2026-06-26. The checks below apply to the prototype reviewed on that date. See the [application README](../README.md) for the current dashboard, data sources and setup.

## 1. Dashboard structure

The Streamlit entry point was `src/dashboard/app.py`. The page title was **Library Seat Management System**. A notice identified the data as simulated and explained its use in prototype validation. The sidebar let users turn automatic refresh on or off at a five-second interval.

The dashboard had two tabs, **Student View** and **Administrator View**. The `load_dashboard_data()` function in `src/dashboard/data_provider.py` read and normalized the data. The entry point assembled the page from the resulting records.

## 2. Student view

The `render_student_view()` function in `src/dashboard/components.py` displayed the data source, the last update times for seat and occupancy data, and the refresh setting.

### Summary and filters

- The summary showed current occupancy against total library capacity, free seats, crowding level and the availability of a 30-minute forecast.
- The dashboard grouped seats by `floor + zone` and counted free, occupied, temporarily unavailable, suspected and unavailable seats.
- It excluded `UNAVAILABLE` seats from the availability calculation. When an area had no usable capacity, the dashboard showed an empty state to avoid division by zero.
- The filters listed only floors and zones present in the seat data. Selecting a floor updated the available zones.

### Seat map and list

The map grouped seat polygons by `floor + zone + camera_id` to keep each camera's coordinate system separate. Each layout showed seat IDs, Chinese status labels and a legend. It omitted camera images and raw polygon coordinates.

The student list exposed only the fields students needed to find seats. It omitted `has_person`, `has_object`, `unattended_minutes`, model confidence and polygon coordinates.

### Occupancy trend

The library occupancy chart included axis labels, units, a legend and the time range. If `forecast_30m` was missing, the chart reported that a forecast for the next 30 minutes was unavailable. It never generated a random forecast line.

## 3. Administrator view

The `render_admin_view()` function in `src/dashboard/components.py` let administrators inspect and locate flagged seats. The header identified the view, marked the data as simulated and showed the refresh setting. If the seat data had no update time, the page displayed a message that the data was unavailable.

- **Overview.** The summary showed the number of temporarily unavailable seats, the count of suspected violations, the seat occupancy rate and the area with the most flagged seats.
- **Flagged seats.** The table included only `POSSIBLY_OCCUPIED` and `SUSPICIOUS` seats. When no seats met those conditions, it displayed an empty state.
- **Map.** Selecting a row displayed the corresponding `floor + zone + camera_id` group. The dashboard used `src/dashboard/seat_layout.py` to highlight the selected seat without displaying camera images or polygon coordinates.
- **Details.** Both the table and the detail view included the seat ID, floor, zone, camera ID, status, person and object detection flags, time that belongings had been unattended and last update time.

## 4. Features outside the midterm scope

Administrators could inspect a flag. They could not confirm a violation, mark a false positive or defer a decision. The prototype did not store the outcome of a review or log administrator actions.

The midterm work also excluded live API integration, real video display, personal identification, database restructuring and production deployment.

## 5. Data sources

The dashboard used local JSON and CSV files. All paths are relative to `library-seat-control-mvp/`.

| File | Purpose |
| --- | --- |
| `output/seat_status.json` | Seat states |
| `output/crowd_status.json` | Library occupancy and crowding |
| `src/data/seats.json` | Seat polygons and layout metadata |
| `src/data/gate_flow.csv` | Simulated entries and exits |

The data provider handled older field names so the UI could use one consistent representation.

## 6. Mock workflow

The team used mock detections to exercise the following sequence.

```text
Image detection -> seat mapping -> state machine -> occupancy statistics -> Streamlit dashboard
```

The simulation contained no real library records or personal identifiers.

## 7. Privacy checks

The dashboard displayed no raw camera images, surveillance screenshots, model confidence scores, names, student IDs or campus card numbers. The midterm workflow did not request or upload real video, access actual gate logs, or read credentials or `.env` files.

## 8. Source review

The team searched `src/dashboard` for the following terms and checked for the associated behavior.

| Area | Terms or controls checked |
| --- | --- |
| Randomly generated operational data | `Math.random`, `random`, `randint`, `uniform` |
| Unsupported workflow fields | `processing_status`, `action_result`, `action_time`, `operator`, `admin_note` |
| Administrator decisions | Confirming a violation, marking an error or deferring a decision |
| Camera images and personal data | Original images, camera frames, names, student IDs and campus card numbers |
| Unsupported metrics | AI Score, System Performance, Active Users and Server Status |

The review found none of these features in the midterm UI. Some terms appeared in the audit notes, refactoring plan or tests that checked their absence.

## 9. Unit tests

```bash
python3 -m unittest discover
```

```text
Ran 50 tests in 0.005s
OK
```

## 10. Compilation check

```bash
python3 -m py_compile src/dashboard/app.py src/dashboard/data_provider.py src/dashboard/components.py src/dashboard/styles.py src/dashboard/seat_layout.py
```

All five files compiled without errors.

## 11. Streamlit health check

```bash
curl -I http://localhost:8501
```

```text
HTTP/1.1 200 OK
```

## 12. Limits of the review

The team verified the local mock workflow. The review did not cover live cameras, real entry logs, a live backend API, authentication, access control, audit logs or the full process for resolving a flag. Missing forecasts stayed unavailable. The checks did not establish how the system would perform under high concurrency or whether it would meet production reliability and security requirements.

## 13. Recommended follow-up

- Capture the planned screenshots and walkthrough using the [manual checklist](evidence/manual_capture_checklist.md).
- Define how the backend will persist administrator decisions before adding controls for those actions.
- Check `camera_id`, `seat_id` and polygon coordinates with the vision team.
- Confirm how the simulated fields map to the data warehouse schema with the data engineering team.
