# Library Seat Management System — Midterm Report Outline

> Historical midterm planning document. The outline covers the mock-data prototype. See the [project README](../../README.md#my-contributions) for the final scope and team contributions.

## 1. Problem and scope

Open with the distinction between an empty seat and a seat where someone has left belongings. Explain why manual inspections alone make it hard to estimate how long a seat has been unattended.

| Stakeholder | Question to address |
| --- | --- |
| Students | Where can I find a free seat, and how crowded is each area? |
| Library staff | Which seats merit an in-person check, and where are they? |
| Data engineering team | Which gate records, warehouse fields, and access permissions are needed? |
| Vision team | Which objects can the detector recognize, and how do camera angles affect seat mapping? |
| Course instructors and mentors | What did the team implement, how did it verify the results, and what limits apply to the data? |

Define the midterm scope as an end-to-end demonstration with simulated data. Live campus integrations, a production API, deployment, and high-concurrency services fall outside this milestone.

## 2. Requirements and success criteria

### Student view

- Identify the data source and the last update time.
- Show headcount, capacity, free seats, and crowding level.
- Summarize availability by floor and zone, with a separate map for each camera.
- Keep detection details, source images, and personal information out of the student view.

### Administrator view

- Count and list seats marked `POSSIBLY_OCCUPIED` or `SUSPICIOUS`.
- Select a seat and locate it on the correct floor, zone, and camera map.
- Show the person and object flags and the time belongings have been unattended.
- Explain why staff actions and persistent case records were deferred.

### Acceptance criteria

The Streamlit application should run locally with JSON and CSV files. Both views should read seat, crowd, and layout data from the same provider. Check field compatibility, malformed inputs, grouping by camera, and the ordering of flagged seats. Record the test and compilation results and identify the evidence behind each metric. Label simulated values and omit unsupported forecasts.

## 3. Technical approach

### Data flow

```text
Image or mock detections
  -> detections.json
  -> seat mapping
  -> mapped_seats.json
  -> seat state machine
  -> seat_status.json
  -> data_provider.py
  -> Streamlit dashboard

Simulated gate_flow.csv
  -> occupancy calculation
  -> crowd_status.json
  -> data_provider.py
  -> occupancy metrics and trend chart
```

### Detection and seat mapping

Describe the YOLOv8 inference entry point and the mock detections used for the demonstration. Target classes include people, backpacks, laptops, books, cups, and bottles. Each `seat_id` identifies a seat with a polygonal region of interest. Keep polygons grouped by `floor`, `zone`, and `camera_id` because cameras have different coordinate systems.

### Seat state rules

| Midterm state | Condition |
| --- | --- |
| `FREE` | No person or belongings detected |
| `OCCUPIED` | A person is present, regardless of belongings |
| `POSSIBLY_OCCUPIED` | Belongings are present without a person for less than 20 minutes |
| `SUSPICIOUS` | Belongings have remained unattended for at least 20 minutes |

The dashboard can also represent a seat that is out of service as `UNAVAILABLE`. The four detection rules above describe the original mock pipeline.

### Occupancy and presentation

Use simulated gate counts or the resulting crowd JSON to show headcount, capacity, crowding level, and historical trends. If `forecast_30m` is missing, explain that no forecast is available.

| Dashboard file | Role |
| --- | --- |
| `app.py` | Page structure |
| `data_provider.py` | Input validation and field compatibility |
| `components.py` | Student and administrator views |
| `seat_layout.py` | SVG seat maps |
| `styles.py` | Status labels and colors |

Explain why the team chose Python. It supports YOLOv8, OpenCV, and data processing in one environment. Streamlit and local files made it possible to demonstrate the workflow before adding a database, a Java service, microservices, or live gate access.

## 4. Work completed by midterm

| Deliverable | Evidence and details to discuss |
| --- | --- |
| Product requirements | [PRD](PRD.md) covering scope, exclusions, and acceptance criteria |
| Data requests | [Integration notes](../INTEGRATION.md) and the internal Smart Campus data request. Obtain permission before sharing the internal document. |
| Technical design | [Technical notes](TECH.md) covering the mock pipeline and model interface |
| Data provider | Compatible fields, separate errors and warnings, and layout metadata used to fill in polygons and missing camera IDs |
| Student view | Data source, key counts, area summaries, seat maps, and occupancy trends |
| Administrator view | Read-only review and location of flagged seats |
| Seat maps | Camera-specific groups, automatic SVG scaling, and escaped labels. The dashboard omits source images. |
| Tests | 50 midterm tests covering the provider, crowding boundaries, SVG rendering, student summaries, and administrator logic |
| Documentation | Application README, dashboard acceptance report, demonstration plan, and [Git safety checklist](git_safety_checklist.md) |

## 5. Evidence and evaluation

- Capture both views using the [manual capture checklist](evidence/manual_capture_checklist.md). Distinguish planned screenshots from files actually collected.
- Report the results of `python3 -m unittest discover` from the [midterm verification record](final_midterm_check.md).
- Use the [dashboard acceptance report](frontend_acceptance_report.md) to explain how to reproduce the seat map, area summary, occupancy trend, and flagged-seat lookup.
- Describe the OpenCV and YOLOv8 approach and the available inference interface. At midterm, the mock-data demonstration provided no evidence of completed model training or live deployment.

## 6. Risks and limitations

Approval for campus data remained uncertain. Camera images require privacy safeguards, and sample data cannot establish how well YOLOv8 generalizes to a real library. Camera coordinates must remain separate. The prototype lacked a live API, persistent staff actions, and a validated 30-minute forecast.

## 7. Proposed work before final delivery

1. Obtain authorized data or approved de-identified examples.
2. Replace mock detections with model outputs and evaluate whether training or calibration improves detection.
3. Confirm the gate data format and test with real or representative inputs.
4. Decide whether a 30-minute forecast is feasible and what evidence would support it.
5. If staff actions are required, specify backend fields and persistence rules first.
6. Rehearse the demo and prepare screenshots, a video, and presentation notes.

## 8. Team contributions

Use the [contribution record](contribution_table_template.md) to connect each member's work to commits, tests, and documentation. The confirmed responsibilities were computer vision and YOLOv8n (Mingze Li), the Streamlit dashboard (Yuhang Zhou), and data engineering, database design, and simulation (Yujie Zhu). Acknowledge instructor and mentor guidance on scope, data access, and technical choices separately.

## 9. AI and tool use

Document how the team used ChatGPT and Codex for planning, documentation, code and test generation, and dashboard redesign proposals. Describe the manual review, unit tests, compilation checks, Streamlit health check, and searches for prohibited content. Verify each claim independently. Refer to the [midterm tool-use disclosure](ai_tool_use_disclosure.md) for details.
