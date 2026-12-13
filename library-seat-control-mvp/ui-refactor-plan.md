# Library seat dashboard refactor plan

> Historical proposal, June 25, 2026. This plan followed the [midterm UI audit](ui-audit.md). It records the design under consideration at that time. Some proposals changed during implementation. See the [application README](README.md) for current setup and behavior.

## Scope

The original `Library Seat Dashboard` combined student and administrator information on one page. The proposed refactor would retain the Streamlit entry point, `streamlit run src/dashboard/app.py`, and use `st.tabs` to separate two tasks. Students need to find a seat and judge how busy the library is. Administrators need to locate flagged seats and review the evidence for each flag.

For this phase, the dashboard would read three local files. The header would identify the data as simulated and for prototype validation only. Every figure would be traceable to the files below.

| File | Purpose |
|---|---|
| `output/seat_status.json` | Seat states, detection flags, durations, and update time |
| `output/crowd_status.json` | Current headcount, capacity, and occupancy history |
| `src/data/seats.json` | Seat identifiers, floor, zone, camera, and polygon coordinates |

The proposed changes use Streamlit, pandas, and the Python standard library. This phase excludes live API access, new database tables, schema changes, and modifications to detection, mapping, or state transitions. It also leaves the real and simulated input files unchanged. No new frontend framework, Java service, FastAPI service, or interactive plotting dependency is required.

## Page layout

The shared header would show the system name, a simulation label, separate update times for seat and occupancy data, and the five-second auto-refresh control. The existing sidebar toggle could remain if its state were visible in the header.

### Student view

| Section | What the student sees | Data and behavior |
|---|---|---|
| Summary | Current headcount and total capacity | Display `current_people / capacity` with units. Show which value is missing if the ratio cannot be calculated. |
| Summary | Available seats | Count `FREE` seats and display the number in seats. An empty list means no seat data are available. |
| Summary | Crowding level | Display a localized label based on `crowd_ratio`. An invalid capacity suppresses the level. |
| Summary | 30-minute outlook | Use `forecast_30m` when available. Otherwise display “Forecast unavailable.” |
| Floor and zone overview | Counts by area and status | Group existing seat records by `floor` and `zone`. Build filters from those records. Disable the controls when no data are available. |
| Seat map | Status and position of each seat | Draw the configured polygons on a neutral canvas. Allow a camera selection or a separate map for each camera in a zone. |
| Seat details | Seat ID, floor, zone, status, and update time | Prompt the student to select a seat if none is selected. |
| Occupancy history | People in the library over time | Plot `history[].total_in_library` against `recorded_at`. Include a title, labeled axes, units, a legend, and the time range. |

The student view omits `has_person`, `has_object`, `object_unattended_minutes`, `unattended_minutes`, model confidence, camera images, and administrator review information. Detailed seat counts used for case review belong in the administrator view.

### Administrator view

| Section | What the administrator sees | Data and behavior |
|---|---|---|
| Summary | Counts of seats with unattended belongings and seats flagged for review | Count `POSSIBLY_OCCUPIED` and `SUSPICIOUS` separately. Suppress both counts when seat data are missing. |
| Summary | Seat usage | Divide the number of `OCCUPIED` seats by total seats minus `UNAVAILABLE` seats. Express the result as a percentage. Exclude both flagged states from the numerator. Show “Usage unavailable” for a missing or nonpositive denominator. |
| Summary | Area with the most flags | Count flagged seats by floor and zone. Report the floor, zone, and count or indicate that no area has flags. |
| Review queue | Flagged seats in priority order | Include only `POSSIBLY_OCCUPIED` and `SUSPICIOUS`. Sort suspicious seats first, then by longest unattended time, then by most recent update. |
| Seat map | Position of the selected seat | Highlight its polygon in the corresponding floor, zone, and camera group. |
| Review details | Basis for each flag | Show person and object detection flags and elapsed minutes. Label missing values as unavailable. |

The sortable queue includes `seat_id`, `floor`, `zone`, `status`, `has_person`, `has_object`, `unattended_minutes`, and `updated_at`. An empty queue should say that no seats are flagged.

The proposed administrator view is read-only. Confirming, dismissing, or deferring a case and recording an action log require persistent fields for `processing_status`, `operator` or `admin_id`, `action_time`, `action_result`, and `admin_note`. A session-only change could mislead another administrator about the outcome of a review.

## Changes to existing controls

| Existing component | Proposed change |
|---|---|
| `Library Seat Dashboard` title | Add a system title and a heading for each role. |
| Auto-refresh toggle and update caption | Keep the toggle, explain its interval, and show both update times. |
| Available and in-use counts | Keep the available-seat count for students. Use the occupied count to calculate administrator seat usage. |
| Unattended belongings and suspected seat holding | Show review counts to administrators. Students see the status of individual seats. |
| Floor selector | Add a zone selector. Populate both from the available records. |
| Four-column `render_seat_grid` | Replace cards with a polygon map. Move person and object flags and elapsed time to the administrator view. |
| `render_crowding` metrics | Clarify labels and units and handle missing values. |
| Streamlit line chart | Retain one chart with time and population axes. Mark the absence of forecast data. |
| Developer instructions in the empty state | Move `python3 -m src.main --mock` to the setup documentation. |

## Implementation responsibilities

All dashboard paths below are relative to `src/dashboard/`.

| File | Planned change |
|---|---|
| `app.py` | Keep the entry point. Call `data_provider.load_dashboard_data()`, render the shared header and role tabs, and refresh without carrying stale defaults into an empty view. |
| `data_provider.py` | Read and validate the three files, normalize field names, join seat geometry, and return data with source metadata, errors, and warnings. |
| `components.py` | Render the role-specific sections and consistent empty states. Read normalized records rather than opening files inside individual controls. |
| `seat_layout.py` | Group seat records by coordinate system and render labeled SVG polygons with selection highlights. |
| `styles.py` | Centralize Chinese status and crowding labels, colors, thresholds, and legend styles. |

The plan also calls for `tests/test_dashboard_data_provider.py`, isolated data under `tests/fixtures/`, and a project-level `.gitignore`. An update to `docs/TECH.md` could document the data adapter after implementation. Files outside the proposed changes include `src/state_machine/rules.py`, `src/detection/*`, `src/seat_mapping/*`, `library_schema_fixed.sql`, and `seat_status_simulation.csv`.

## Data adapter

The proposed return structure keeps the presentation layer independent of file formats and leaves room for a future API source.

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

An error blocks only the affected component. A warning leaves the page usable. When a timestamp cannot be parsed, preserve the original value and report a warning. Missing data must never silently become `capacity=1`, `current_people=0`, or `crowd_level=low`.

### Seat fields

Use `output/seat_status.json.seats[]` as the primary record and join `src/data/seats.json` by `seat_id`. Check for duplicate IDs before joining.

| Field | Normalized type | Mapping and validation |
|---|---|---|
| `seat_id` | string | Unique seat identifier from the status record. |
| `floor` | string | Accept an integer or string and normalize to a string. Fall back to configuration when missing. |
| `zone` | string | Use the record or configuration. Leave an unknown zone empty. |
| `camera_id` | string or null | Prefer the status record, then the configured camera. This field determines the coordinate system. |
| `status` | string | Preserve unknown values, emit a warning, and show “Unknown status.” Never treat an unrecognized value as `FREE`. |
| `has_person`, `has_object` | Boolean or null | Read the detection flags directly for administrator review. |
| `unattended_minutes` | integer or null | Accept `object_unattended_minutes`, `suspect_duration`, or `unattended_minutes`. |
| `updated_at` | string or null | Use the seat timestamp if present. The midterm file provided only the top-level `updated_at`. |
| `polygon` | list of coordinate pairs or null | Read from the matching seat configuration. |

### Occupancy fields

The adapter reads `output/crowd_status.json`. It rejects negative counts and flags counts above capacity as data-quality warnings while retaining the reported number.

| Field | Normalized type | Mapping and validation |
|---|---|---|
| `current_people` | integer or null | Use `latest.total_in_library` or the future API field `current_num`. |
| `capacity` | integer or null | Require a positive value. Otherwise return `invalid_capacity`. |
| `crowd_ratio` | float or null | Divide `current_people` by `capacity` only when both inputs are valid. |
| `crowd_level` | string or null | Derive from the ratio using the proposed thresholds below. |
| `recorded_at` | string or null | Read `latest.recorded_at`. |
| `history` | list | Preserve the time series in `history[]`. |
| `forecast_30m` | dictionary or null | No source field existed during the audit. Leave this empty until forecasts are supplied. |
| `data_source` | string | Use `mock` for the prototype and reserve `api` for live integration. |

The proposed crowding thresholds are `LOW` below 50%, `MEDIUM` from 50% to below 75%, `HIGH` from 75% to below 90%, and `FULL` at 90% or above.

## Seat map

Group seats by `floor + zone + camera_id`. A single SVG must contain polygons from only one camera coordinate system. Use `st.selectbox` to select a seat or a flagged record, then highlight the corresponding polygon. This approach avoids adding a dependency for direct clicks on polygons.

1. Require at least three valid coordinate pairs per polygon. Skip invalid geometry and return a layout error.
2. Calculate the bounds of the group's coordinates, add padding, and use an SVG `viewBox` to scale the layout.
3. Escape external text with `html.escape`, including `seat_id`, `floor`, `zone`, and `camera_id`. Build SVG only from validated coordinates and escaped values.
4. Draw each `<polygon>` on a neutral canvas. Add a `<text>` label for the seat ID and a thicker outline for the selected seat. Keep camera images and personal identifiers out of both views.
5. Render the SVG with `st.markdown(svg_html, unsafe_allow_html=True)`. The built-in `streamlit.components.v1.html` was the proposed fallback if rendering proved unreliable.

The legend pairs labels with colors. These are the English equivalents of the proposed Chinese labels.

| Status | Label | Color | Meaning |
|---|---|---|---|
| `FREE` | Free | Green | Available for use |
| `OCCUPIED` | In use | Blue | A person is present |
| `POSSIBLY_OCCUPIED` | Temporarily unavailable | Orange | An unattended item may be present |
| `SUSPICIOUS` | Suspected seat holding, pending review | Red | Administrator review is needed |
| `UNAVAILABLE` | Unavailable | Gray | Closed or under maintenance |

The prototype should recognize `UNAVAILABLE` if a source supplies it. Do not create example closures just to populate the map.

## Missing data and errors

| Condition | Adapter code | Expected behavior |
|---|---|---|
| Missing seat file or malformed JSON | `missing_file`, `invalid_json` | Show a read error in both views. |
| Required field absent | `missing_field` | Identify whether seat or occupancy data are unavailable. |
| Empty seat list | `empty_seats` | Show “Seat data unavailable” and disable seat filters. |
| Missing layout file or unusable geometry | `missing_polygon`, `invalid_polygon` | Show “Seat layout unavailable” and retain other usable data. |
| Duplicate seat ID | `duplicate_seat_id` | Report a read error and prevent an ambiguous join. |
| Missing occupancy file | `missing_file` | Show “Occupancy data unavailable” to students. Omit unsupported figures for administrators. |
| Malformed occupancy JSON | `invalid_json` | Report a read error in both views. |
| Missing or nonpositive capacity | `invalid_capacity` | Explain that capacity is unavailable. Suppress ratios that depend on it. |
| Empty history | `empty_history` | Show an empty chart state. Keep the review queue available. |
| Missing forecast | `missing_forecast` | Show “Forecast unavailable” in the student view. Omit projections in the administrator view. |

## Test plan

Use Python's `unittest` with `tests/fixtures/` or temporary directories. Tests should give the same results across repeated runs without depending on or changing `output/*.json` or `src/data/`.

| Test | Expected result |
|---|---|
| Duration aliases | Each of the three source fields maps to `unattended_minutes`. |
| Headcount aliases | Both `latest.total_in_library` and `current_num` map to `current_people`. |
| Crowding boundaries | `0.49 → LOW`, `0.50 → MEDIUM`, `0.74 → MEDIUM`, `0.75 → HIGH`, `0.89 → HIGH`, `0.90 → FULL`. |
| Invalid capacity | Missing, zero, and negative values suppress the crowding calculation. |
| Data errors | Missing files, malformed JSON, missing fields, empty seats, and empty history produce the appropriate messages. |
| Geometry | Join by seat ID, distinguish missing polygons, and keep cameras in separate layout groups. |
| Queue order | Sort by status priority, then descending unattended minutes, then most recent timestamp. |
| Unknown status | Keep the page usable, show an unknown-state label, and preserve the source value. |

## Implementation sequence and acceptance criteria

### Step 0. Record the plan and protect local files

At the time of the proposal, the working directory had no Git repository. The planning phase covered `ui-refactor-plan.md` and a proposed `.gitignore`. No Git initialization, staging, or commit was part of this phase.

Exclude virtual environments (`.venv/` and `venv/`), `__pycache__/`, `*.pyc`, `.env`, `.env.*`, `.streamlit/secrets.toml`, model weights (`*.pt` and `*.onnx`), photos, videos, `data/raw/`, `data/private/`, and `output/`. Review the candidate file list before staging. Keep original library footage, surveillance frames, real gate records, credentials, and personal data out of version control.

### Step 1. Implement the adapter and tests

Add `styles.py`, `data_provider.py`, the provider tests, and test fixtures. Verify the mappings, error states, camera boundaries, thresholds, and unknown-state handling above. Check that all tests pass without modifying sample data.

### Step 2. Build the student view

Update `app.py` and add `components.py` and `seat_layout.py`. Verify that students can identify simulated results, assess crowding, compare areas, locate seats, and tell when projections are unavailable. Check chart labels and make sure no detection flags or unattended durations appear.

### Step 3. Build the administrator view

Update the same three files to provide the summary, priority queue, seat selection, and supporting evidence. Check that the map highlights the selected seat, that the queue includes only the two flagged states, and that the interface makes no claims about actions that have been taken.

### Step 4. Exercise empty and invalid inputs

Check `components.py` and `data_provider.py` against every condition in the error table. Confirm that missing data never produce plausible default counts or developer commands in the UI.

### Step 5. Validate the local prototype

The proposed checks used the original launch command from the application directory.

```bash
python3 -m src.main --mock
python3 -m py_compile src/dashboard/app.py src/dashboard/data_provider.py src/dashboard/components.py src/dashboard/seat_layout.py src/dashboard/styles.py
streamlit run src/dashboard/app.py
```

Check that the page opens at desktop width without horizontal overflow, that each indicator serves a clear purpose, and that the two views expose only the information appropriate to their audiences. Trace the displayed values back to local JSON and check for invented figures or random projections.

## Rollback

Before implementation, copy the affected files or create a version-control checkpoint after reviewing the files to be included. The original plan proposed initializing Git and committing a checkpoint if approved. No such commands were run as part of planning.

To reverse the dashboard changes manually, restore the prior `src/dashboard/app.py` and remove the newly introduced `data_provider.py`, `components.py`, `seat_layout.py`, and `styles.py` from `src/dashboard/`. The plan can be retained as a historical record.
