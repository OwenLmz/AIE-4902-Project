# Library Seat Management System Reconstruction Project

> Historical refactor proposal. The final dashboard does not implement every suggestion below. See the [current application README](README.md).

Generating date: 2026-06-25
Based on the document: `ui-audit.md` and the product/technology identified at this stage.
Implementation of the boundary: This document only sets the plan and does not change the code.

## 0. Additional requirements confirmed

- Add `camera_id` to the unified Seat field model.
- Polygon coordinates are drawn in `floor + zone + camera_id` groups; multiple camera coordinates may not be mixed with the same seating chart.
- If there are more than `camera_id` in the same area, dashboard provides `camera_id` selectors or displays more than one seating chart by camera.
- This round is preceded by `.gitignore` and cannot be directly executed `git add.`.
- Step 1 adds light automatic testing and uses the Python Standard Library `unittest` without adding a large dependency.
- Test using `tests/fixtures` or a temporary directory without relying on or modifying the `output/*.json` that is being used.
- SVG/HTML output shall be transposed to the polygon and automatically zoom in coordinates using `viewBox`.
- The data adaptive layer distinguishes `errors` from `warnings`.

## 1. Reshaping Targets

Reconstruct the current single page as a clear, interpretable, traceable source of MVP Dashboard:

- Continue to use Streamlit without changing startup mode: `streamlit run src/dashboard/app.py`.
- Use `st.tabs` divided into " Student View " and " Administrator View ".
- All page indicators can be traced back to `output/seat_status.json`, `output/crowd_status.json` and `src/data/seats.json`.
- Show clearly " simulated data " only for prototype validation.
- No random data are used, no prediction data are forged, and no misleading figures are shown by default.
- Draws seat layouts using `src/data/seats.json` polygon.
- Use `floor + zone + camera_id` as a seat layout group boundary.
- This round does not access the real API, does not add a database and does not modify the AI status machine.

This round does not require new third-party dependency. The existing Streamlit, pandas and Python Standard Library is sufficient to complete tabs, tables, circuits, HTML/SVG polygon layouts and JSON; no large dependency is introduced to click polygon.

## 2. Page Information Architecture

Current page:

- `Library Seat Dashboard`

Reconstructed page will be started by `src/dashboard/app.py` but will be divided into:

1. Student View
2. Administrator View

Suggested structure:

```text
Library Seat Management System
Data Status Area: Simulated Data, only for prototype validation / seat update time / ocupancy update time / auto refresh

[Student views]
  Core indicators
  Floor and regional overviews
  Seating Layout
  Seat Details
  Occupancy trends

[Administrator View]
  Management overview
  Unusual list of seats
  Anomalous seating map
  Unusual details
```

## 3. List of student view components

| Regional | Component | Data field | Presentation rules | Empty data processing |
|---|---|---|---|---|
| Page Status Area | Page Title | Hard-coded Title | `Library seat status` | Not applicable |
| Page Status Area | Status of data sources | `data_source` | Fixed display 'simulalated data 'for prototype authentication only | Not applicable |
| Page Status Area | Seat data update time | `seat_updated_at` | From Seating Status File | Missing display "no seating data " |
| Page Status Area | occupancy data update time | `crowd_updated_at` | From occupancy status file | Show an empty state when history is unavailable |
| Page Status Area | Auto Refresh Switches | UI Controls | Keep 5 seconds to refresh | Not applicable |
| Core indicator areas | Current population/ total capacity | `current_people`, `capacity` | Show `current_people / capacity` | Missing display "no data available " or " capacity data missing " |
| Core indicator areas | Number of currently vacant seats | seat `status == FREE` | The unit shall be a seat. | Seat list displays "no seat data for now " |
| Core indicator areas | Current congested level | `crowd_level`, `crowd_ratio` | Chinese display: low / medium / crowded / close to full load | Show 'Capacity Data Missing 'when Capacity is invalid |
| Core indicator areas | Future 30 minute trend | `forecast_30m` | If not currently available, show "projected data not available for the time being" | No false predictions generated |
| Floor and regional overviews | Area List/ Card | Summary of `floor`, `zone`, status | Dynamics grouped by existing Seat data | No seat display "no seat data for now " |
| Seating Layout | Polygon Seat Chart | `polygon`, `seat_id`, `status` | neutral blank canvassing polygon, do not display surveillance images | No polygon display "no seat layout data for now" |
| Seating Layout | floor/regional filter | `floor`, `zone` | Only existing data generation options | No data disables or shows empty status |
| Seat Details | Selected seat details | `seat_id`, `floor`, `zone`, `status`, `updated_at` | Do not show has_person / has_object / unattended_minutes | No Show " Please Select a Seat " |
| Occupancy trends | Occupancy history chart | `history[].recorded_at`, `history[].total_in_library` | Title, length of cross-axis, number of vertical axes, legend, time frame | Show an empty state when history is unavailable |

Student state Chinese name:

| Backend Status | Student-side display |
|---|---|
| `FREE` | Free |
| `OCCUPIED` | In use |
| `POSSIBLY_OCCUPIED` | Not available for the moment |
| `SUSPICIOUS` | Suspended Seat holding (to be confirmed) |
| `UNAVAILABLE` | Not Available |

The student view shall not be displayed:

- `has_person`
- `has_object`
- `object_unattended_minutes`
- `unattended_minutes`
- Model confidence
- Original Image
- Administrator handles information

## 4. List of administrator view components

| Regional | Component | Data field | Presentation rules | Empty data processing |
|---|---|---|---|---|
| Management overview | Not available for the time being | `status == POSSIBLY_OCCUPIED` | The unit shall be a seat. | No Seat display "no data available" |
| Management overview | Number of spected Seat holding | `status == SUSPICIOUS` | The unit shall be a seat. | No Seat display "no data available" |
| Management overview | Current actual seating usage | `OCCUPIED / (total_seats - UNAVAILABLE)` | percentage; POSCIBLY_OCCUPIED and SUSPICIOUS do not count molecules | Could not close temporary folder: %s |
| Management overview | Unusual maximum area | Press `floor + zone` polymeric anomaly | Show floor, area, anomaly | No anomaly indicates "no anomaly area" |
| Unusual list of seats | Sortable Tables | `seat_id`, `floor`, `zone`, `status`, `has_person`, `has_object`, `unattended_minutes`, `updated_at` | Only `POSSIBLY_OCCUPIED` and `SUSPICIOUS` | No anomaly indicates "no abnormal seating for now" |
| Unusual list of seats | Sort Logic | `status`, `unattended_minutes`, `updated_at` | SUSPICIOUS priority, with a longer duration and a closer update | Not applicable |
| Unusual seating. | Polygon Layout | `polygon`, `seat_id`, `status` | Highlight the selected seat by ID | No polygon display "no seat layout data for now" |
| Unusual details | Basis of judgement | `has_person`, `has_object`, `unattended_minutes` | Visible to administrators | The missing field shows " Data Not Available " |

This round does not implement the Administrator Operating Button:

- Confirming
- Tag Error
- Not yet.
- Operation Log

Reason: The current backend and data files do not have sustainable fields such as `processing_status`, `operator`, `action_time`, `action_result` and `admin_note`. The fake processing status that exists only in Dashboard session should not be used to disguise it as a real result.

## 5. Retain, modify, delete existing components

| Existing Component | Current Location | Processing | Annotations |
|---|---|---|---|
| Page title `Library Seat Dashboard` | `app.py` | Modify | Change to System Title + Tabs View Title |
| Toggle `Auto-refresh every five seconds` | `app.py` sidebar | Retain and adjust | Move to the page status area or keep sidebar, but must display refreshing meaning |
| Caption `Seat status last updated` | `app.py` | Modify | Show both the seat update time and the occupancy update time |
| Free metric | `app.py` | Keep and modify | Students View Shows "The number of currently vacant seats " |
| Useing metric | `app.py` | Modify | Admins are used to calculate usage; students are not shown individually in active numbers |
| There's nobody there, metric. | `app.py` | Modify | For student end read semantic "not available for the time being"; adminend display number of POSSIBLY_OCCUPIED |
| Suspected seat holding | `app.py` | Modify | Admin view highlights; students view only through seating status |
| Okay, fine selfbox. | `app.py` | Modify | Add a regional filter with options generated by existing data dynamics |
| Four rows of seat cards | `render_seat_grid` | Delete & Replace | Replace with polygon seat layout |
| Human/material detection text | `render_seat_grid` | Move to Administrator View | The student must not be shown. |
| cumulative text of unattended belongings | `render_seat_grid` | Move to Administrator View | The student must not be shown. |
| Oh, yeah, yeah, yeah, yeah, yeah, yeah, yeah, yeah. | `render_crowding` | Modify | Change of name, supplement unit, supplement data missing state |
| Streamlit Default Line Chat | `render_crowding` | Modify | Keep a clear contour chart with no hints for additions to titles, legends, time frames and projections |
| Develop command empty state | `render_seat_grid` | Delete | Do not show `python3 -m src.main --mock` to real users |

## 6. Documents to be modified

| Documentation | Operation | Specific content |
|---|---|---|
| `.gitignore` | Add | Exclude virtual environments, caches, keys, models, videos, pictures, private data and `output/` |
| `src/dashboard/app.py` | Modify | Change to page assembly layer: load the adaptable layer data, render `st.tabs` and call the student/admin render function |
| `src/dashboard/data_provider.py` | Add | Read local JSON, handle missing/damaged/field compatibility, return unified field model and data source metadata |
| `src/dashboard/components.py` | Add | State labels, core indicators, regional overviews, anomaly tables, occupancy diagrams, etc. |
| `src/dashboard/seat_layout.py` | Add | Generate neutral SVG/HTML seat layout according to `src/data/seats.json` polygon |
| `src/dashboard/styles.py` | Add | Centralized Chinese name, colour, crowding level threshold, legend style |
| `tests/test_dashboard_data_provider.py` | Add | Use `unittest` overwrite fields compatible, crowded grade, error status, polygon grouping, abnormal sorting, unknown state |
| `tests/fixtures/*` | Add | Independent test JSON, do not modify `src/data` and `output` |
| `docs/TECH.md` | Optional Changes | dashboard data suitability statements only after code completion; no change in plan phase for current round |

No change:

- `src/state_machine/rules.py`
- `src/detection/*`
- `src/seat_mapping/*`
- `library_schema_fixed.sql`
- `seat_status_simulation.csv`
- Real or simulated data content

Git protection request:

- The current item is not a Git repository.
- Ready `.gitignore`, excluding at least `.venv/`, `venv/`, `__pycache__/`, `*.pyc`, `.env`, `.env.*`, `*.pt`, `*.onnx`, video files, photo files, `data/raw/`, `data/private/`, `output/`, `.streamlit/secrets.toml`.
- Do not submit original library videos, monitoring frames, authentic entries records, personal data, keys or model files.
- The list of documents to be included in Git should be exported after the creation of `.gitignore`; no implementation of `git add` and committee will take place until confirmed.
- This round does not initialize Git, does not execute `git add.`.

## 7. Specific changes for each document

### `src/dashboard/app.py`

- Keeps the original start-up entrance.
- Deletes the direct field compatible logic, such as `capacity = crowd_status.get("capacity", 1)`.
- Change to call `data_provider.load_dashboard_data()`.
- Add `st.tabs(["Student view", "Administrator view"])`.
- Displays data sources, updates, error tips according to the condition of the suitable layer returned.
- Keeps automatically refreshing logic, but does not display old default numbers when data is missing.

### `src/dashboard/data_provider.py`

Duties:

- Read `output/seat_status.json`.
- Read `output/crowd_status.json`.
- Read `src/data/seats.json`.
- The processing file does not exist and JSON is damaged.
- Aligns the multi-source field to the dashboard field.
- Merge Seat status with polygon.
- Returns data and error state, which is not judged as compatible with scattered fields in the UI component.
- Mark `data_source = "mock"` for displaying " simulated data " on page, only for prototype validation.
- Keeps the return structure with the same name for the future, but does not introduce complex abstractions.
- Read `output/seat_status.json.seats[].camera_id` first, and when missing, press `seat_id` to be completed from `src/data/seats.json`.
- Check `seat_id` for repetition.
- Converts `floor` to a string.
- Verify whether `status` is a known item, leaving the unknown state with the original value and returning the warning, without defaulting to `FREE`.
- Verify `current_people >= 0`.
- Verify `capacity > 0` otherwise returns `invalid_capacity`.
- Display is allowed at `current_people > capacity`, but returns data quality warning.
- Timetamps retain original values when they cannot be parsed and return warning.
- If `zone` is missing, remain empty and do not falsify the name of the area where it does not exist.

### `src/dashboard/components.py`

Duties:

- Rendering student status areas, core indicators, regional overviews, seat details, occupancy trends.
- Render an overview of the administrator, list of anomalies, details of anomalies.
- Only the uniform field model is consumed, and the file is not read directly.
- All missing data are shown through the unified file.

### `src/dashboard/seat_layout.py`

Duties:

- Read `polygon` which has been merged into a Seat object.
- Calculating the boundaries of all canvassings.
- Draws seats with SVG `<polygon>`.
- Every polygon display `seat_id`.
- Sets the colour, frame and legend according to `status`.
- Supports the selection of the Seat_id Highlight Style.
- No original camera images are displayed and no real surveillance background is relied upon.
- Take the seats in groups `floor + zone + camera_id` and do not mix different camera coordinates.

Interactive alternatives:

- MVP first selects a seat or an abnormal seat using `st.selectbox`.
- SVG is responsible for space positioning and highlighting.
- Do not introduce large dependencies for clicking polygon.

### `src/dashboard/styles.py`

Duties:

- Centralizes the status Chinese name.
- Concentration defines the status colour.
- Centralized definition of crowding level thresholds.
- Centralized definition of crowded class Chinese name.
- Avoid thresholds and colours scattered in multiple components.

## 8. Data Compatibility Layer Design

Suggested structure for return:

```python
{
    "data_source": "mock",
    "seat_updated_at": "...",
    "crowd_updated_at": "...",
    "seats": [...],
    "crowd": {...},
    "errors": {
        "seat": None,
        "crowd": None,
        "layout": None
    },
    "warnings": []
}
```

Selected seat details

| Error Code | PageBook |
|---|---|
| `missing_file` | Data Reading Failed |
| `invalid_json` | Data Reading Failed |
| `missing_field` | Seat data not available / ccupancy data not available |
| `empty_seats` | No seating data available |
| `invalid_capacity` | Capacity data is missing |
| `empty_history` | _Other Organiser |
| `missing_forecast` | Projected data not available for the time being |
| `duplicate_seat_id` | Data Reading Failed |
| `missing_polygon` | No seat layout data available |
| `invalid_polygon` | No seat layout data available |

Compatibility layer principle:

- Do not use misleading defaults.
- Do not default the missing `capacity` to 1.
- Do not default the missing `current_people` to 0.
- Do not turn the missing `crowd_level` default to low.
- Do not show the development command on the real page.
- Warning doesn't block page rendering, and it's not until the corresponding component is blocked.

## 9. Unified field model

### Seat

| Fields | Type | Annotations |
|---|---|---|
| `seat_id` | string | Seat unique number |
| `floor` | int/string | ♪ floor ♪ |
| `zone` | string | Regional |
| `camera_id` | string/null | Camera number. The same layout coordinates the boundary. |
| `status` | string | `FREE/OCCUPIED/POSSIBLY_OCCUPIED/SUSPICIOUS/UNAVAILABLE` |
| `has_person` | bool/null | Do you detect a person? The administrator can see |
| `has_object` | bool/null | The administrator can see if the item has been detected. |
| `unattended_minutes` | int/null | Over the duration of unattended belongings, as can be seen by the administrator |
| `updated_at` | string/null | Last update time |
| `polygon` | list[list[number]]/null | Seating Layout Coordinates |

### Crowd

| Fields | Type | Annotations |
|---|---|---|
| `current_people` | int/null | Current number of people in the premises |
| `capacity` | int/null | Total library capacity |
| `crowd_ratio` | float/null | `current_people / capacity` |
| `crowd_level` | string/null | `LOW/MEDIUM/HIGH/FULL` |
| `recorded_at` | string/null | ccupancy data recording time |
| `history` | list | Number of persons in the library |
| `forecast_30m` | dict/null | 30 min projection for the future; currently empty |
| `data_source` | string | `mock` or the future `api` |

## 10. Existing Field Map

### Seat Field Map

| Uniform Fields | Current source field | Annotations |
|---|---|---|
| `seat_id` | `output/seat_status.json.seats[].seat_id` | Direct Map |
| `floor` | `output/seat_status.json.seats[].floor`, if missing, can be completed by `src/data/seats.json` | No fake does not exist floor |
| `zone` | `output/seat_status.json.seats[].zone`, if missing, can be completed by `src/data/seats.json` | Do not falsify areas that do not exist. |
| `camera_id` | Priority `output/seat_status.json.seats[].camera_id`, completed by `src/data/seats.json[].camera_id` if missing | For grouping drawings by coordinates |
| `status` | `output/seat_status.json.seats[].status` | Add dashboard support to `UNAVAILABLE` |
| `has_person` | `output/seat_status.json.seats[].has_person` | Visible to administrators |
| `has_object` | `output/seat_status.json.seats[].has_object` | Visible to administrators |
| `unattended_minutes` | `object_unattended_minutes` or `suspect_duration` | Synonym fields are harmonized in the adaptive layer |
| `updated_at` | Use `output/seat_status.json.updated_at` when a level field is missing | There is no independent update time for the level Seat |
| `polygon` | `src/data/seats.json[].polygon` | Press `seat_id` to merge |

### Crowd Field Map

| Uniform Fields | Current source field | Annotations |
|---|---|---|
| `current_people` | `output/crowd_status.json.latest.total_in_library` | Compatible Future API`current_num` |
| `capacity` | `output/crowd_status.json.capacity` | Missing or < = 0 do not count |
| `crowd_ratio` | `current_people / capacity` | Capability when valid |
| `crowd_level` | Calculated by `crowd_ratio` | Do not continue to rely on the old `low/medium/high` default |
| `recorded_at` | `output/crowd_status.json.latest.recorded_at` | Last record time for occupancy |
| `history` | `output/crowd_status.json.history[]` | Retain historical numbers |
| `forecast_30m` | Current No Fields | Show "Projection data not available for the time being" |
| `data_source` | Adaptive layer fixed `mock` | Page display simulated data tab |

## 11. Polygon Seat Map Achievement Scheme

Means of implementation:

- Generates SVG using the Python string.
- Render through `st.markdown(svg_html, unsafe_allow_html=True)`.
- If `st.markdown` is unstable for SVG, `streamlit.components.v1.html` can be used, which is part of the Streamlit built-in module and is not considered to be additional third-party dependence.
- The size of the canvas is automatically calculated by all polygon coordinates, adding padding.
- Each Seat generation:
  - `<polygon points="...">`
  - Show `<text>` `seat_id`
- Status colour from `styles.py`.
- The selected seat uses a more sketchy side or frame highlight.
- Below is a legend with text and colour both expressing the state.
- For the texts `seat_id`, `floor`, `zone` and `camera_id` read `html.escape`.
- Validates that polygon contains at least three valid coordinates.
- Ignores the illegal coordinates and returns the specified wrong state.
- Automatically scale the original image coordinates using SVG `viewBox`.
- Do not spell unreconciled external strings.
- The same SVG draws only polygon in the same `floor + zone + camera_id` group.

Status visual advice:

| Status | Chinese | Purpose | Colour Recommendations |
|---|---|---|---|
| `FREE` | Free | Available seats | Green |
| `OCCUPIED` | In use | Normal occupation | Blue |
| `POSSIBLY_OCCUPIED` | Not available for the moment | Student view avoidance of misuse; administrator end abnormality observation | Orange |
| `SUSPICIOUS` | Suspended Seat holding (to be confirmed) | The administrator's focused. | Red |
| `UNAVAILABLE` | Not Available | Maintenance/Closure | Grey |

Do not:

- Do not display original surveillance images.
- No camera background.
- Do not introduce large visual dependency.
- Do not falsify `UNAVAILABLE` seats for displaying effects.

## 11.1 Automatic Test Schemes

Step 1 uses the Python Standard Library `unittest` without adding pytest, etc. dependencies.

| Test Theme | Overwrite content |
|---|---|
| Seat field compatibility | An average map of `object_unattended_minutes`, `suspect_duration` and `unattended_minutes` is `unattended_minutes` |
| Crowd field compatibility | `latest.total_in_library`, future API `current_num` average map to `current_people` |
| Congested Level Borders | `0.49 -> LOW`, `0.50 -> MEDIUM`, `0.74 -> MEDIUM`, `0.75 -> HIGH`, `0.89 -> HIGH`, `0.90 -> FULL` |
| Invalid capacity | Capability missing, 0, less than 0 |
| Data Error | File does not exist, JSON damage, Seats is empty, hestory is empty |
| Polygon Merge | Press Seat_id; missing polygon returns a clear state; different camera_id does not merge into the same layout group |
| Abnormal Seat Sorting | `SUSPICIOUS` priority, `unattended_minutes` longer priority, `updated_at` update priority |
| It's an anomaly. | Unknown state does not crash, display "unknown state", not default <x0" `FREE` |

Test data constraints:

- Test using `tests/fixtures` or a temporary directory.
- Do not depend directly on the current `output/*.json`.
- Do not modify existing data in `src/data` and `output`.
- Repeated running test results must be stable.

## 12. Empty data and error status scheme

| scene | Student View | Administrator View |
|---|---|---|
| Seat file does not exist | Show Data Reading Failed | Show Data Reading Failed |
| Seat JSON Damage | Show Data Reading Failed | Show Data Reading Failed |
| Seat list is empty | Show "Sitting data not available " | Show "Sitting data not available " |
| Playout file does not exist or Poland is missing | Show "no seat layout data for now " | Show "no seat layout data for now " |
| Crowd file does not exist | Show "Occupancy data not available" | Do not show ccupancy-related defaults |
| Crowd JSON Damage | Show Data Reading Failed | Show Data Reading Failed |
| Capability missing or < = 0 | Show 'Capacity Data Missing ' | Usage display "No data available" |
| It's empty. | Show "Occupancy data not available" | Does not affect the anomaly list |
| Forecast does not exist | Show "Projection data not available for the time being" | Do not show projections |

## 13. Backend Fields that are still missing

The following fields cannot be forged during this cycle and can only be recorded as follow-up gaps:

| Missing field | Purpose | Impact |
|---|---|---|
| `forecast_30m` | Future number of students 30 minutes/trend | Currently, only the "projected data are not available for now" |
| `processing_status` | Administrator Process Status | Operating buttons not implemented during current cycle |
| `operator` / `admin_id` | Records Processor | Operating logs not implemented in current cycle |
| `action_time` | Record processing time | Operating logs not implemented in current cycle |
| `action_result` | Record processing results | None of the treatment closed rings in this round |
| `admin_note` | Manage Remarks | Not available for current round |
| Seat `updated_at` | Independent update time for each seat | Current global use `seat_updated_at` |
| Source field `UNAVAILABLE` | No seating source available | Dashboard supports, but does not forge data |

## 14. Discrepancies not achieved in the current round

- Do not access real API.
- Do not introduce Vue, React, Java, FastAPI or a new Dashboard framework.
- No new database table is added.
- No changes to the database structure.
- Do not change the AI status machine.
- Do not modify the logic of detection, mapping, status machine operations.
- Do not modify the contents of a real data file or simulated data file.
- Do not generate random predictions.
- Do not display original camera images.
- Do not achieve the administrator's confirmation of Seat holding, mark error, hold-up, operation log.
- Do not introduce large dependencies to click polygon.

## 15. Step-by-step sequence

### Step 0: Update the plan and Git ignore the rule

_Other Organiser

- Modify `ui-refactor-plan.md`
- Add `.gitignore`

Work:

- Writes `camera_id` coordinates to the boundary, Git sensitive data protection, automatic testing, SVG security, data validation.
- Output list of documents to be included in Git.
- Do not initialize Git, do not execute `git add`.

Acceptance and acceptance criteria:

- `.gitignore` Covers sensitive and large file types.
- It is planned that the current round will not modify databases, status machines, real data files.

### Step 1: Add configuration, data adaptation layer and automatic testing

_Other Organiser

- Add `src/dashboard/styles.py`
- Add `src/dashboard/data_provider.py`
- Add `tests/test_dashboard_data_provider.py`
- Add `tests/fixtures/*`

Work:

- Defines the status Chinese name, colour, crowding level threshold.
- Reads three local data files.
- Uniform Seat and Crowd fields.
- Press Seat_id to merge polygon and camera_id.
- Press `floor + zone + camera_id` to generate playout groups.
- Deletes the misleading default policy.
- Add autotest.

Acceptance and acceptance criteria:

- The missing file, the JSON damage, and the missing field all return the specified error state.
- `capacity <= 0` does not calculate the level of congestion.
- No such misleading default values `capacity=1`, `current_people=0` and `crowd_level=low` appear.
- Unknown state does not collapse, not default `FREE`.
- The different `camera_id` polygon does not merge into the same layout group.
- Automatic testing passes.

### Step 2: Achieving Student View

_Other Organiser

- Modify `src/dashboard/app.py`
- Add/Modify `src/dashboard/components.py`
- Add `src/dashboard/seat_layout.py`

Work:

- Add `st.tabs`.
- Students tab display status areas, core indicators, regional overviews, seating layouts, seating details, occupancy trends.
- The students hide the details of the tests.
- The lack of projections indicates that “projected data are not available for the time being”.

Acceptance and acceptance criteria:

- The page clearly displays " simulated data ", which is used only for prototype validation.
- Students do not display `has_person`, `has_object`, `unattended_minutes`.
- The seating chart uses polygon instead of a fixed four-line card.
- The charts contain titles, units, legends, time frames.

### Step 3: achieve administrator view

_Other Organiser

- Modify `src/dashboard/app.py`
- Modify `src/dashboard/components.py`
- Modify `src/dashboard/seat_layout.py`

Work:

- The administrator tab displays the management overview.
- Displays the list of abnormal seats.
- Sort an abnormal seat according to the sorting rules.
- Select a high-profile seat map after an abnormal seat.
- Displays the manager's basis for judgement.

Acceptance and acceptance criteria:

- The list of anomalies contains only `POSSIBLY_OCCUPIED` and `SUSPICIOUS`.
- Sorts in line with the SUSPICIOUS priority, the duration priority, and the update time priority.
- No treatment buttons and false processing status.
- Do not display original images or personal identity information.

### Step 4: Empty data and error status check

_Other Organiser

- Modify `src/dashboard/components.py`
- Modify `src/dashboard/data_provider.py`

Work:

- Overwrite file does not exist, JSON damage, field is missing, empty list, invalid capacity, empty history, no forecast.
- Deletes the development command hint for the user.

Acceptance and acceptance criteria:

- Show " seating data not available " when seating is missing.
- Show "no data available for octopacy" when ocupancy is missing.
- Reading failed to display " Data Reading Failed ".
- Ineffective capacity displays " absence of capacity data ".
- No projection indicates that “projected data are not available for the time being”.

### Step 5: Operation Validation

Validation command:

```bash
python3 -m src.main --mock
python3 -m py_compile src/dashboard/app.py src/dashboard/data_provider.py src/dashboard/components.py src/dashboard/seat_layout.py src/dashboard/styles.py
streamlit run src/dashboard/app.py
```

Acceptance and acceptance criteria:

- Streamlit page can be opened normally.
- Page does not contain random business data.
- Page does not have any meaning for the indicator.
- Separation of student/manager information.
- Desktop width does not spill horizontally.
- Current data sources can be traced to local JSON.

## 16. Summary of acceptance standards for each step

| Steps | Receiving and Inspection Point |
|---|---|
| Step 0 | Plans updated, `.gitignore` created, not implemented Git initialized or submitted |
| Step 1 | Data suitability layer returns the unified field; error status is clear; no misleading default value |
| Step 2 | The student view answers the questions about congestion, space, area, availability of seats, availability of projections. |
| Step 3 | The administrator view allows for the view of abnormal seats, duration, basis of judgement and spatial location |
| Step 4 | All empty data, errors and missing fields have a clear user file |
| Step 5 | The project maintains its original start-up mode and the page is running without expansion |

## 17. Rollback Programme

The current item is not a Git repository. It is recommended to initialize Git or at least copy the relevant files before formally changing the code.

Manual roll-back paths after implementation of the current re-engineering cycle:

- Restore `src/dashboard/app.py` to the pre-modification version.
- Delete new file:
  - `src/dashboard/data_provider.py`
  - `src/dashboard/components.py`
  - `src/dashboard/seat_layout.py`
  - `src/dashboard/styles.py`
- Retain or delete this plan document as required.

If the user approves initialization of Git, it is recommended to create a checkpoint before restructuring:

```bash
git init
git add .
git commit -m "checkpoint before dashboard refactor"
```

The above orders will not be carried out at this stage of the plan.
