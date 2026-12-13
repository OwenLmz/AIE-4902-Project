# Library Seat Management System — Midterm Evidence Package

> Historical midterm evidence record, June 26, 2026. The results below apply to the mock-data prototype. See the [project README](../../README.md#my-contributions) for the final scope and Mingze Li's vision work.

This record separates the implementation and test results available at midterm from the screenshots and video the team still planned to capture. Paths in code spans are relative to `library-seat-control-mvp/`.

## 1. Implemented modules

| Module | Midterm scope | Source |
| --- | --- | --- |
| Detection | YOLOv8 inference and mock input | `src/detection/yolo_detector.py` |
| Seat mapping | Assign detections to seat polygons | `src/seat_mapping/mapper.py` |
| Seat state machine | Track unattended belongings and classify seats | `src/state_machine/rules.py` |
| Occupancy baseline | Calculate headcount and crowding | `src/utils/crowding.py` |
| Mock pipeline | Run all processing stages | `src/main.py` |
| Data provider | Normalize and validate dashboard inputs | `src/dashboard/data_provider.py` |
| Dashboard styles | Display status labels and colors | `src/dashboard/styles.py` |
| Seat map | Draw polygons in camera-specific groups | `src/dashboard/seat_layout.py` |
| Student view | Show availability and occupancy trends | `src/dashboard/components.py` |
| Administrator view | Review and locate flagged seats | `src/dashboard/components.py` |
| Automated tests | Verify the midterm implementation | `tests/` |

## 2. Evidence by processing stage

### Detection and seat mapping

The detector accepts a mock input or runs Ultralytics YOLOv8 on an image. The resulting JSON records bounding boxes for people and objects. The mapper associates each detection with a seat using the `seat_id` and polygon in `src/data/seats.json`.

To trace a detection, compare `output/detections.json` with `output/mapped_seats.json` and the seat definitions. Keep the run log and a screenshot of the example JSON alongside the relevant test results.

### Seat state machine

A person at a seat produces `OCCUPIED`. An empty seat with no belongings produces `FREE`. If only belongings are present, the state machine accumulates unattended time across sampling intervals. The state changes from `POSSIBLY_OCCUPIED` to `SUSPICIOUS` when the timer reaches 20 minutes under the default settings.

Compare the rules with the seat records in `output/seat_status.json` and the status shown on the dashboard.

### Occupancy statistics

Simulated entries and exits in `src/data/gate_flow.csv` determine the estimated headcount. The output in `output/crowd_status.json` includes capacity, crowding level, and the occupancy history used in the trend chart.

### Dashboard data provider

The provider merges seat records with polygons and camera IDs. It accepts `object_unattended_minutes` and `suspect_duration` for unattended time, plus `latest.total_in_library` and `current_num` for headcount. It reports invalid or missing data through `errors` and `warnings`. See `tests/test_dashboard_data_provider.py` for empty and malformed inputs.

### Student and administrator views

Students can inspect the data source, last update, free seat count, area summaries, seat maps, and occupancy trends. They can filter by floor and zone. Detection details and personal identifiers are excluded.

Staff can compare occupied seats with those flagged for unattended belongings and identify areas with many flagged seats. Selecting a row highlights the seat on the map for its floor, zone, and camera. Staff can review detection details but cannot record a decision in this version.

The dashboard checks are in `tests/test_dashboard_components.py`. The midterm list also referenced `step3a-verification.md`, a separate administrator-view record that is absent from this checkout.

## 3. Planned screenshots

The midterm run did not capture screenshots automatically. The following filenames were proposed for manual captures under `docs/evidence/screenshots/`. See the [capture checklist](evidence/manual_capture_checklist.md).

| View | Proposed filename | What to show |
| --- | --- | --- |
| Student | `student_summary.png` | Source and key figures |
| Student | `student_area_overview.png` | Floor and zone summaries |
| Student | `student_seat_layout.png` | Seat polygons for one camera |
| Student | `student_seat_detail.png` | A selected seat's details |
| Student | `student_crowd_trend.png` | Historical occupancy |
| Administrator | `admin_summary.png` | Overview of seats needing review |
| Administrator | `admin_anomaly_table.png` | Flagged seats in priority order |
| Administrator | `admin_seat_highlight.png` | Selected seat highlighted on its map |
| Administrator | `admin_anomaly_detail.png` | Evidence behind the flag |

## 4. Suggested recording sequence

1. Open the Streamlit dashboard and point out the simulated data source.
2. Read the student summary, change the floor and zone, and inspect a seat.
3. Show the occupancy trend and explain the time range.
4. Switch to the administrator view and review the counts and flagged seats.
5. Select a seat, locate its highlighted polygon, and explain what triggered the flag.
6. Show that the dashboard omits source images and personal identities. Explain that staff can review cases but cannot record actions.

## 5. Recorded test results

The team ran the following command at midterm.

```bash
python3 -m unittest discover
```

```text
Ran 50 tests in 0.005s
OK
```

The tests covered field compatibility, crowding thresholds, invalid capacity, missing files, malformed JSON, polygon merging, camera grouping, and unknown seat statuses. Dashboard tests checked student area summaries, occupancy trends, administrator counts, sorting and selection of flagged seats, and the absence of fabricated case-management fields.

## 6. Requirements and implementation

| Requirement | Implementation |
| --- | --- |
| Detect people and objects | `src/detection/yolo_detector.py` |
| Associate boxes with seats | `src/seat_mapping/mapper.py` |
| Compute seat status and apply the 20-minute threshold | `src/state_machine/rules.py` |
| Display crowding level | `src/utils/crowding.py` and `src/dashboard/data_provider.py` |
| Display seat status | `src/dashboard/app.py` and `src/dashboard/components.py` |
| Refresh the dashboard automatically | `src/dashboard/app.py` |
| Run the demo locally | Streamlit with JSON and CSV files |

## 7. Limitations at midterm

The demo used mock data without live camera or gate access. The prototype had no custom-trained model, live backend API, persistent staff actions, or permissions system. Production deployment, a security audit, and high-concurrency testing were outside the scope of this milestone.

## 8. Work remaining before the final presentation

- Capture the screenshots and record the walkthrough.
- Agree on detection JSON fields with the vision team and warehouse mappings with the data engineering team.
- If staff need to record decisions, define the backend fields and persistence rules.
- Rehearse the full demonstration and check that the submission excludes temporary files, caches, and sensitive data.
