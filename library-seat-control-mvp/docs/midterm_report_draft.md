# Smart CampusLibrary Seat Management System Draft report

Date: 2026-06-26

## 1. Project overview

The project is oriented towards the Smart Campus scene and aims to build a prototype MVP course “Library Seat Management System”. The project concerns that library seating is limited, but students often have difficulty knowing which seats are really free in time, and that managers are unable to identify long-term unincorporated, sub-holding.

The current project does not pursue production-level systems, but rather validates a functional data closed ring:

```text
Image or mock detection - >seat state map - > occupancy analysis - > Streamlit dashboard
```

The core of the system is not a stand-alone training model, but connects AI testing, seat space mapping, time-series rules, and dashboard visualization. The current Dashboard validates prototypes using mock / example data, but has not yet accessed the school real camera, the realentry system or the real backend API.

## 2. Needs and success criteria

The main needs of the student side are to quickly view the seating status of the library, including the current number of people in the library, library capacity, the number of vacant seats, crowding class, an overview of the floor area and seating layout.

The administrator ' s end is currently positioned as the View and Position base version. The main requirements are to look at the temporarily unavailable seat holding, to locate the Polygon seating chart following the selection of the abnormal seating to the appropriate floor, area and camera view, and to see the basis of the test, such as whether a person is detected, objects are detected, duration of unattended belongings and last update time.

At the current stage, it is clear that the administrator's confirmation of Seat holding, marking error, suspense, operating logs and processing states will not be achieved, as these functions require real back-end fields and durable design support. In order to avoid misleading, this MVP does not falsify these treatments in Dashboard.

The criteria for success at this stage include:

- Dashboard can run;
- Both the student view and the administrator's view can be displayed;
- Data enters the page by unifying `data_provider.py`;
- Do not show meaningless indicators, random business data, false processing status and sensitive information;
- Automatic testing, compilation and examination of Streamlit ' s health pass;
- Midterm experience can be traced back to code, document, test or screenshot.

## 3. Technical route and system architecture

The project uses a MVP technical route dominated by Python. The test layer uses YOLOv8/mock tests, seat mapping uses `seat_id + polygon`, seat status determination uses a rule-state machine, Occupancy uses simulation data or Crowd JSON, dashboard displays use Streamlit.

The current project structure is as follows:

- `src/detection/`: detection logic, supporting YOLOv8 and mock output;
- `src/seat_mapping/`: seat map logic;
- `src/state_machine/`: seat state machine;
- `src/utils/`: IO and Occupancy statistics;
- `src/dashboard/`:Streamlit Dashboard;
- `tests/`: Automatic testing;
- `docs/`: PRD, technical note, acceptance and midterm report.

On the data stream, the results will be sent to JSON, which will then be mapped by the seat. The status machine will output the seat status according to information such as "Is there an item ", "unatended belongings ". Dashboard will read `output/seat_status.json`, `output/crowd_status.json` and `src/data/seats.json` by `data_provider.py` and then send it to the page assembly for presentation.

The seating layout is drawn using Polygon. Because of the different image coordinates of different cameras, it is currently being rendered in `floor + zone + camera_id` groups to avoid forced consolidation of the polygon of different cameras into the same system.

## 4. Current Completed Tasks

### 4.1 PRD and Technical Documents

The project has resulted in a MVP PRD and a technical description that identifies the project objectives, non-targets, status rules and operating modalities. Corresponding evidence includes `docs/PRD.md` and `docs/TECH.md`.

### 4.2 Data Compatibility Layer

The Dashboard Data Harmonization Layer is located at `src/dashboard/data_provider.py`. The module is responsible for reading seat status, occupancy status and seat layout data, and for harmonizing field models. It supports old field compatibility, such as `object_unattended_minutes`, `suspect_duration`, `latest.total_in_library` and `current_num`. It also returns `errors` and `warnings` to avoid displaying misleading default values on pages when data is missing or abnormal.

### 4.3 Student View

The student view has achieved data source status, core indicators, floor and regional overviews, floor / regional screening, Polygon seating layout, occupancy trend chart and seating list preview. The student side shows only meaningful information for students and does not show `has_person`, `has_object`, `unattended_minutes`, polygon original coordinates or personal identity information.

### 4.4 Administrator View

The administrator view has achieved basic viewing and positioning capability. The current page includes the administrator status area, management overview, abnormal seating list, abnormal seating selection, Polygon Highlight Positioning Chart and abnormal seating details. The abnormal list contains only `POSSIBLY_OCCUPIED` and `SUSPICIOUS` and updates the order of preference according to priority given to maintained sea holding, unattended priorities for longer periods of time and updates.

The administrator view does not contain operational buttons to confirm Seat holding, mark miscalculation, suspension, etc., nor does it generate false fields such as `processing_status`, `action_result`, `operator`, `admin_note`.

### 4.5 Polygon Seat Layout

Polygon's seat layout is generated by `src/dashboard/seat_layout.py`. The module verifies that polygon contains at least three valid coordinates, transposes the external text to HTML, uses the SVG `viewBox` automatic alignment range and expresses the seating status in colour and text. The page does not display original video of the camera or the original polygon coordinates.

### 4.6 Testing and acceptance

The current project has 50 tests covering data field compatibility, crowded level boundaries, invalid capacity, non-existent files, JSON damage, polygon merger, different `camera_id` subgroups, unknown status, student-end overview, administrator anomaly statistics and sequencing logic.

The dashboard acceptance report is at `docs/frontend_acceptance_report.md` and the evidence package at `docs/midterm_evidence_package.md`.

## 5. Evidence and the assessment

Current audience includes:

- PRD:`docs/PRD.md`
- Technical Note: `docs/TECH.md`
- Dashboard Receiving and Inspection Report: `docs/frontend_acceptance_report.md`
- Step 3A Administrator View Validation: `step3a-verification.md`
- Mine experience package: `docs/midterm_evidence_package.md`
- README:`README.md`
- Automatic test: `tests/`
- Git security check: `docs/git_safety_checklist.md`

The final results of the midterm check are recorded at `docs/final_midterm_check.md`. Current tests, compilations, and Streamlit health checks are passed.

The screenshot should cover the core student-end indicators, the regional overview, the Polygon seating layout, the occupancy trend, as well as the administrator-side management overview, the anomaly list, the high-lighted positioning and unusual details. The screen should display the full Dashboard operating process from the student view to the administrator's view and indicate that the current system does not display original images, does not identify individuals, and does not provide administrator processing buttons.

## 6. Challenges, risks and constraints

The greatest limitation is that the data are still mock/ example data that do not represent the real library environment. School real cameras and entry Gates data relate to privacy, data access and security boundaries, and need to be accessed or used in compliance.

YOLOv8 still needs validation in a real library, especially under occlusion, different camera angles, visually similar objects, and changes in lighting. The seat map must keep different camera coordinate systems separate; polygons from different `camera_id` values must not be drawn together.

In terms of system functionality, there is currently no access to real API, no administrator to handle closed loops, and no real `forecast_30m` prediction model. The current Dashboard displays only "no forecast data available for the time being" when forecasting is missing, and does not forge prediction lines or numbers.

## 7. Final Delivery Scheme

The next phase proposes to start by adding manual screens and screens to form a reportable video. Then you need to confirm the true detection of JSON fields with your graphic algorithm students, confirm the data warehouse fields and the entry data formats with your data builders.

If the final display does require the administrator to process the closed loop, the backend field and the durable logic should be designed before the operation buttons are implemented to avoid falsifying the treatment only in the dashboard session.

## 8. Description of team division of labour and contribution

The current team members include Yuhang Zhou, Mingze Li, and Yujie Zhu. The specific contribution in the final report will require team communication, which cannot directly replace the actual contribution record with a template. The contribution sheet template is organized at `docs/contribution_table_template.md`.

The division of labour is known to include dashboard design and seating rule recognition, image identification algorithms, data warehouse construction. The midterm report should match each member ' s completed tasks to specific documents, documents, screenshots or test evidence.

## 9. AI / Tool-use Disclosure

This project uses ChatGPT / Codex support project discussion, PRD collation, data application documentation, dashboard restructuring proposal, code generation, test generation, and midterm documentation. AI output is manually reviewed, cell testing, compiler check, Streamlit health check, forbidden item search and functional boundary review.

The team is responsible for the correctness, security and originality of the final submission and does not consider the AI output as an unverified fact. The complete draft is available at `docs/ai_tool_use_disclosure.md`.
