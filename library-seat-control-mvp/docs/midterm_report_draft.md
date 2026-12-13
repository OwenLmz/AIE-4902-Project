# Smart Campus Library Seat Management System

> Historical midterm report draft, June 26, 2026. This document describes the prototype at the midterm review. The [project README](../../README.md#my-contributions) describes the final implementation and the team's division of work.

## 1. Project overview

Students looking for a place to study often cannot tell whether a seat is available until they reach it. A bag on an empty chair also raises a question for library staff. Has someone stepped away briefly, or have the belongings been unattended for a long time?

We built a prototype that connects object detection, seat mapping, time-based rules, and a Streamlit dashboard. The dashboard shows students where to look for seats and gives staff a way to locate seats that may need a closer look.

```text
Image or mock detections -> seat mapping -> seat states -> Streamlit dashboard
Simulated gate counts    -> occupancy statistics       -> Streamlit dashboard
```

The midterm demo used sample data. It had no connection to campus cameras, the library's entry gates, or a live backend API.

## 2. Requirements and success criteria

Students need the current headcount, library capacity, free seat count, and crowding level. They should be able to compare floors and zones, then inspect a seat map for the area they choose.

Staff need to locate a flagged seat and understand what triggered the flag. Selecting a seat should open the map for its floor, zone, and camera. The details should show whether the detector found a person or belongings, how long the belongings have been unattended, and when the record was last updated.

The administrator view is read-only. Confirming a suspected case, marking a false positive, or deferring a decision would require persistent records and an action log. The prototype leaves those actions out.

We used the following criteria for the midterm review.

- Both dashboard views load and use the same data provider.
- Each displayed metric can be traced to an input or a documented calculation.
- The dashboard identifies simulated data, flags missing inputs, and keeps personal information out of both views.
- Unit tests, compilation checks, and the Streamlit health check pass.
- Each claim in the report has supporting code, documentation, test results, or a captured example.

## 3. Architecture and data flow

The Python application reads YOLOv8 detections or built-in examples. The mapper associates bounding boxes with seat polygons. The state machine then uses the presence of people and belongings and the previous seat record to determine each seat's status. A separate calculation estimates library occupancy from simulated gate counts.

| Directory | Responsibility |
| --- | --- |
| `src/detection/` | YOLOv8 inference and mock detections |
| `src/seat_mapping/` | Matching detections to seat IDs |
| `src/state_machine/` | Seat status and unattended time |
| `src/utils/` | File I/O and occupancy statistics |
| `src/dashboard/` | Data validation, layouts, and Streamlit views |
| `tests/` | Automated checks |
| `docs/` | Requirements, design notes, and midterm evidence |

The dashboard reads `output/seat_status.json`, `output/crowd_status.json`, and `src/data/seats.json` through `src/dashboard/data_provider.py`. Seat polygons use camera-specific image coordinates. To keep those coordinates meaningful, the dashboard draws a separate map for each combination of floor, zone, and camera ID.

## 4. Implementation at midterm

### 4.1 Requirements and design

The [product requirements](PRD.md) and [technical notes](TECH.md) document the goals, exclusions, status rules, and steps for running the prototype.

### 4.2 Data provider

The provider normalizes several field names used by earlier versions of the pipeline. For example, it accepts both `object_unattended_minutes` and `suspect_duration` for unattended time, and both `latest.total_in_library` and `current_num` for headcount. It returns `errors` and `warnings` so the dashboard can distinguish missing or invalid data from a measured value of zero.

### 4.3 Student view

Students can check when the data was updated, compare floors and zones, filter the map, preview the seat list, and view occupancy trends. The student view omits `has_person`, `has_object`, `unattended_minutes`, raw polygon coordinates, and identifying information.

### 4.4 Administrator view

Staff can review summary counts, select a flagged seat, and inspect its location and detection details. The list includes only `SUSPICIOUS` and `POSSIBLY_OCCUPIED` seats. It puts suspicious cases first, then sorts by the longest unattended time and the most recent update.

The dashboard does not invent records for `processing_status`, `action_result`, `operator`, or `admin_note`.

### 4.5 Seat maps

The renderer in `src/dashboard/seat_layout.py` checks that each polygon has at least three valid points, escapes external text before inserting it into HTML, and fits the drawing to an SVG `viewBox`. Color and text indicate seat status. Users see neither camera footage nor raw coordinates.

### 4.6 Tests

The 50 midterm tests covered field compatibility, crowding thresholds, invalid capacity, missing files, malformed JSON, polygon merging, camera grouping, unknown statuses, student summaries, and the counts and ordering of flagged seats.

## 5. Evidence and evaluation

The [final midterm check](final_midterm_check.md) records successful unit tests, compilation, and a Streamlit health check. Supporting materials include the [dashboard acceptance report](frontend_acceptance_report.md), [evidence package](midterm_evidence_package.md), [Git safety checklist](git_safety_checklist.md), application README, and tests. The original checklist also referenced a separate administrator-view check, `step3a-verification.md`, which is absent from this checkout.

The planned screen recording starts with student metrics, the area overview, the seat map, and the occupancy trend. It then follows a flagged seat from the administrator summary to the highlighted map and detection details. Screenshots and the recording still required manual capture at the time of the review.

## 6. Risks and limitations

Sample data cannot establish how well the system works in a real library. Camera and gate data require authorization and appropriate privacy controls. Detection still needs evaluation under occlusion, changes in lighting, different camera angles, and visually similar objects.

There was no live API, persistent administrator workflow, or validated 30-minute forecasting model at midterm. When `forecast_30m` was missing, the dashboard displayed a message that no forecast was available.

## 7. Next steps proposed at midterm

Capture the demo, agree on the detection JSON fields with the vision team, and confirm the warehouse schema and gate data format. If the final demo requires staff to act on a flagged seat, define the backend fields, persistence rules, and action log before adding controls to the dashboard.

## 8. Team contributions

At midterm, the team planned to document each member's work with code, tests, or screenshots. The [contribution record](contribution_table_template.md) now reflects the confirmed division of work. Mingze Li was responsible for computer vision and YOLOv8n, Yuhang Zhou for the Streamlit dashboard, and Yujie Zhu for data engineering, database design, and simulation.

## 9. AI and tool use

The team used ChatGPT and Codex to discuss requirements, organize the product requirements and data requests, propose dashboard changes, generate code and tests, and draft midterm materials. We reviewed the outputs, ran unit tests and compilation checks, checked the Streamlit service, searched for prohibited content, and verified that the report described only the features implemented at that stage.

The team remains responsible for the correctness, security, and originality of its submission. AI output alone is insufficient evidence for a project claim. See the [midterm tool-use disclosure](ai_tool_use_disclosure.md).
