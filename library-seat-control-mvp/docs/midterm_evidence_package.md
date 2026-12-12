# Midterm Submission Edition Package

Date: 2026-06-26

This document is used for the Midterm Report reference to organize the current MVP completed content, evidence files, suggestions, and screenshot scripts.

## 1. List of currently completed modules

| Module | Status | Main code file |
| --- | --- | --- |
| YOLO / mock Test Layer | MVP completed | `src/detection/yolo_detector.py` |
| Seating Map Layer | MVP completed | `src/seat_mapping/mapper.py` |
| I don't know what you're talking about. | MVP completed | `src/state_machine/rules.py` |
| ccupancy statistics baseline | MVP completed | `src/utils/crowding.py` |
| End-to-end mock main process | MVP completed | `src/main.py` |
| Dashboard Data Harmonization Layer | Completed | `src/dashboard/data_provider.py` |
| Dashboard Styles and Status Files | Completed | `src/dashboard/styles.py` |
| Polygon Seat Layout | Completed | `src/dashboard/seat_layout.py` |
| Student View | MVP completed | `src/dashboard/components.py` |
| Administrator View and Position View | Basic version completed | `src/dashboard/components.py` |
| Autotest | Completed | `tests/` |

## 2. Description of function for each module

### 2.1 Detective layers

- Supporting mock detection output;
- Supporting the targeting of images through Ultralytics YOLOv8;
- Output `person` with item class detection JSON.

Type of evidence:

- (a) Code files;
- mock output JSON;
- (a) Run logs;
- Test JSON screenshot.

### 2.2 Seating map

- Define seat ROI using `seat_id + polygon`;
- Map the test box to a specific seat;
- Output of the results of the human and material tests for each seat.

Type of evidence:

- `src/data/seats.json` polygon definition;
- Map output JSON;
- Unit testing.

### 2.3 Seat state Machine

- (b) Output of seating status based on the results of human and object tests;
- Supporting `FREE`, `OCCUPIED`, `POSSIBLY_OCCUPIED`, `SUSPICIOUS`;
- Support the accumulation of unattended belongings;
- No one reached the threshold before entering the threshold.

Type of evidence:

- Status machine code;
- Example: `output/seat_status.json`
- Examples of test applications;
- Dashboard state display screenshot.

### 2.4 ccupancy statistics baseline

- (b) The number of people in the library is calculated using analogueentry data;
- Output capacity, current numbers, crowding levels and historical ccupancy.

Type of evidence:

- `src/data/gate_flow.csv`;
- `output/crowd_status.json`;
- A screenshot of the trend of occupancy.

### 2.5 Dashboard Data Harmonization Layer

- (a) Unified reading of seats, ocupancy, layout, JSON;
- Compatible old fields:
  - `object_unattended_minutes`
  - `suspect_duration`
  - `latest.total_in_library`
  - `current_num`
- Merge `camera_id` with polygon;
- returns `errors` and `warnings`;
- Do not forge default values on the UI layer.

Type of evidence:

- `src/dashboard/data_provider.py`;
- `tests/test_dashboard_data_provider.py`;
- Testing of empty and abnormal data.

### 2.6 Student view

- Displays data sources and updates;
- (a) Display core indicators;
- Show an overview of floor and the region;
- Supporting floor/ area filters;
- Displays the layout of the Polygon seat by camera;
- Show the trend of occupancy;
- The details of the administrator's test or personal identity information are not displayed.

Type of evidence:

- Dashboard screenshot;
- `src/dashboard/components.py`;
- `tests/test_dashboard_components.py`.

### 2.7 Administrator View and Position View

- Displays the administrator's page status area;
- Displays the currently unavailable seat holding, actual seat usage, and abnormally high area;
- Displays the list of abnormal seats;
- Support for the selection of abnormal seats;
- Display the map by `floor + zone + camera_id`;
- Highlighted selection of abnormal seats;
- Displays the details of the abnormal seats;
- Do not provide a treatment button or a false processing state.

Type of evidence:

- Dashboard screenshot;
- `step3a-verification.md`;
- `tests/test_dashboard_components.py`.

## 3. List of suggested screenshots

The current environment does not save automatic intercepts. Please open a manual screenshot after Streamlit in the local browser and save it to:

`docs/evidence/screenshots/`

Student suggestions screenshot:

- `student_summary.png`: Data sources and core indicators;
- `student_area_overview.png`: floor and regional overview;
- `student_seat_layout.png`: Polygon seat layout;
- `student_seat_detail.png`: details of seats;
- `student_crowd_trend.png`: trend map of occupancy.

Admin's suggested screenshot:

- `admin_summary.png`: Management overview;
- `admin_anomaly_table.png`: list of abnormal seats;
- `admin_seat_highlight.png`: abnormally high-profile seating;
- `admin_anomaly_detail.png`: Anomalous seat details.

## 4. Suggested screen script

1. Open Streamlit Dashboard.
2. Displays the data sources and core indicators of the student view.
3. Toggle floor/ area filter.
4. Select the seat and see the details of the seat.
5. See the trend map of occupancy.
6. Switches to the administrator view.
7. Check out the abnormal overview.
8. Select an unusual seat.
9. Show Polygon Highlighted Positioning.
10. Displays the details of the abnormal seats.
11. Indicates that the current system does not display original images, does not identify individuals and does not provide false administrator processing buttons.

## 5. Summary of test results

Run command:

```bash
python3 -m unittest discover
```

Results:

```text
Ran 50 tests in 0.005s
OK
```

Coverage includes:

- Field compatibility;
- Crowd level boundary;
- (a) Ineffective capacity;
- The file does not have damage to JSON;
- polygon merges with camera_id group;
- (a) Unknown status;
- Overview of student-end areas;
- Trends in occupancy;
- Overview of managers;
- Anomalous seating;
- Select an abnormally high seat;
- Disables the generation of false processing fields.

## 6. Correlation with PRD/Technology

| PRD / Technical Route Requirements | Current Achieved |
| --- | --- |
| Image - > Test Results | `src/detection/yolo_detector.py` |
| Test Results - > Seat Map | `src/seat_mapping/mapper.py` |
| SeatMap - > Status Machine | `src/state_machine/rules.py` |
| There's no one here for 20 minutes. | `src/state_machine/rules.py` |
| Overcrowding level of octopancy | `src/utils/crowding.py` with `src/dashboard/data_provider.py` |
| Dashboard Show seating status | `src/dashboard/app.py` with `src/dashboard/components.py` |
| Auto Refresh | `src/dashboard/app.py` |
| Simple to run MVPs | Local JSON / CSV + Streadlit |

## 7. Organisation

- Currently, the mock data is mainly used and does not represent real cameras and realentry data.
- Could not close temporary folder: %s
- The administrator was not able to process the rings.
- Permission system not achieved.
- No self-defined model trained.
- No production-level deployment, safety audit or high-level co-optation.
- No automated browser screenshots were generated and the evidence package provides a list of manual screenshots.

## 8. Residual tasks before Final declaration

- Adds the final demonstration screens and screens.
- Confirms the true detection JSON field format with the image algorithm students.
- The data warehouse field map was confirmed with students in data construction.
- Determines whether a manager is required to handle the closed loop; if so, define the back-end field and the durability logic.
- Take one end-to-end demonstration rehearsal.
- Clean up temporary, cache and sensitive documents that should not be submitted.
