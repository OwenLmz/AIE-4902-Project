# Midterm Report Outline

This outline is used to organize the curriculum midterm report. The report should make it clear that the current project is the MVP prototype of the curriculum, that Dashboard uses mock/ illustrative data and has not yet been connected to the school real system.

## 1. Project Overview and Problem Statement

### 1.1 Project background

- There is a strain on the library ' s self-study seating resources.
- Traditional manual inspections have made it difficult to detect long-term issues such as the holding of empty seats in time.
- The Smart Campus scenario allows for the establishment of an interpretable seating status management prototype in combination with image recognition, seat mapping and a rule-state machine.

### 1.2 Users and stakeholders

- Students: Wish to quickly view the availability of vacant seats and regional overcrowding.
- Librarian: Wants to locate unusual seats to assist on-site patrols.
- Data-building member: responsible for follow-up data fields, entry data, warehouse structure.
- Image Algorithms: Responsible for the detection of models, field identification and camera perspective.
- Course teacher / mentor: Focus on project scope, technical route, achievement of evidence and ethical boundaries.

### 1.3 Core pain points

- The empty seat is invisible with the seat holding.
- Itemsseat holding lacked an explanatory basis for judgement.
- Different camera coordinates cannot be combined directly.
- Data requests and privacy borders affect the progress of real system access.

### 1.4 Project scope

- Current stage focus end to end of MVP.
- Core link: test results - > seat map - > status machine - > Dashboard.
- No production-level access systems, real API, high co-operation services or real deployment.

## 2. Requirements and Success Criteria

### 2.1 Student demand

- View data sources and updates.
- Read the current number of people, capacity, number of vacant seats and overcrowding levels in the library.
- View the floor/ regional overview.
- Seat layouts are viewed from the point of view of floor, region, camera.
- No test details, original images or personal identity information are displayed.

### 2.2 Admin-end needs

- View the abnormal seat count.
- See the list of seats `POSSIBLY_OCCUPIED` and `SUSPICIOUS`.
- Select an abnormal seat to position the corresponding `floor + zone + camera_id` layout.
- Check the basis of the tests, e.g., if there is a person, if there is anything, and if the duration of the tests is unattended.
- The Administrator Operator buttons and processing rings are not implemented at this stage.

### 2.3 Non-functional requirements

- Use Python / Streamlit / JSON / CSV to keep MVP simple to run.
- Do not rely on complex backends and databases.
- It does not forge real data, it does not forge predictions, it does not display personal identity information.
- Tests cover field compatibility, anomaly data, polygon grouping and administrator abnormal sorting.

### 2.4 Success indicators

- Can run Dashboard.
- You can display the student view and the administrator view.
- You can read seating, occupancy and layout data from the Unified Data Layer.
- It can be checked through automatic testing and compilation.
- Can provide retroactive access.

## 3. Technical Approach and Architecture

### 3.1 General technical route

- Python as the core development language.
- YOLOv8 / mock Detects as level detection.
- Polygon ROI as SeatMapping Layer.
- The rule-state machine is the core of the seating status judgement.
- CSV / JSON as MVP data carrier.
- Streamlit as dashboard Dashboard.

### 3.2 Data flows

```text
image/mock detection
  -> detections.json
  -> seat mapping
  -> mapped_seats.json
  -> state machine
  -> seat_status.json
  -> data_provider.py
  -> Streamlit Dashboard
```

ccupancy link:

```text
gate_flow.csv/mock crowd data
  -> crowd_status.json
  -> data_provider.py
  -> crowd metrics and trend chart
```

### 3.3 YOLO / CV identification link

- Target categories include people, school bags, computers, books, water cups, etc.
- The current MVP supports the mock detection output and also maintains the YOLOv8 call entrance.
- Midterm does not claim to have completed training in or on-line deployment of a real environmental model.

### 3.4 Polygon seat mapping

- Use only `seat_id` for each seat.
- Each seat has a polygon/ ROI.
- The coordinates are grouped by `floor + zone + camera_id`.
- Different `camera_id` polygon does not mix drawing.

### 3.5 Status machines

- `FREE`: no person or belongings.
- `OCCUPIED`: There's someone.
- `POSSIBLY_OCCUPIED`: There is nothing but a threshold.
- `SUSPICIOUS`: Nothing lasts long enough to reach the rule threshold.
- `UNAVAILABLE`: No seats available.

### 3.6 ccupancy analysis

- Current use of simulated entry dates/crowd JSON.
- Output of current population, capacity, crowding levels, historical trends.
- There is no real `forecast_30m` display of “projected data not available for the time being”.

### 3.7 Streamlit Dashboard

- `app.py` Responsible for page organization.
- `data_provider.py` is responsible for data reading, compatibility and validation.
- `components.py` is responsible for student viewing and administrator viewing.
- `seat_layout.py` is responsible for the SVG / polygon seating chart.
- `styles.py` is responsible for status files and colours.

### 3.8 Why is the current MVP using Python

- Eco-compatibility with YOLOv8, OpenCV, Data Processing.
- Streadlit can quickly form a demonstration of Dashboard.
- JSON / CSV reduces data dependence and facilitates the course mitterm presentation.
- Avoiding premature introduction of Java, micro-services, access systems and database complexity.

## 4. Progress and Implemented Work

### 4.1 PRD

- MVP objectives, scope, non-targets and acceptance criteria have been developed.
- Evidence: `docs/PRD.md`.

### 4.2 Data requests

- There is a data request / integration class document.
- Evidence: `Smart Campus Data Request (internal, not included)`, `INTEGRATION.md`.
- Prior to submission, confirmation is required as to whether inclusion in the warehouse or annex to the report is permitted.

### 4.3 Technical survey

- A technical description has been developed.
- Evidence: `docs/TECH.md`.

### 4.4 Data Compatibility Layer

- Achieved `data_provider.py`.
- Supports field compatibility, error and warning, polygon merge, `camera_id` completion.

### 4.5 Student View

- Status of data, core indicators, regional overviews, seating layouts and occupancy trends achieved.

### 4.6 Administrator View

- Basic viewing and positioning capabilities have been achieved.
- Do not perform administrator operation buttons and fake processing.

### 4.7 Polygon Seat Chart

- Grouped by `floor + zone + camera_id`.
- SVG `viewBox` has been used to adapt to the coordinates range.
- External text has been transposed and no original camera images are displayed.

### 4.8 Tests

- There are already 50 examples.
- Covers data compatibility, Crowd boundary, polygon, secure SVG, student view aggregation, administrator anomaly logic.

### 4.9 README and acceptance documents

- Updated README.
- A Dashboard acceptance report, video package and Git security check list have been generated.

## 5. Evidence and Evaluation

### 5.1 Interceptive evidence

- The student end and administrator end screen are to be supplemented manually.
- For the list, see `docs/evidence/manual_capture_checklist.md`.

### 5.2 Test results

- `python3 -m unittest discover`
- The current results are recorded at `docs/final_midterm_check.md`.

### 5.3 Dashboard Receiving and Inspection Report

- Evidence: `docs/frontend_acceptance_report.md`.

### 5.4 OpenCV baseline / technical survey findings

- OpenCV / YOLOv8 is reserved for the current technical route.
- The midterm report should be carefully described as “technology route and MVP interface ready” and does not claim to have completed real model training.

### 5.5 Current MVP Effects

- Can run Streamlit Dashboard.
- The seating status, regional overview, polygon layout, occupancy trends and ad hoc location of managers have been demonstrated.
- The current effect is based on mock/ example data.

## 6. Challenges, Risks, and Limitations

- Uncertainties in data requests.
- Camera images relate to privacy and data compliance.
- mock data does not represent real business distribution.
- Could not close temporary folder: %s
- No administrator handles closed loops.
- No real `forecast_30m`.
- The generalization capacity of the YOLO model in the real library environment still needs to be validated.
- Different camera coordinates need to be strictly isolated by `camera_id`.

## 7. Plan to Final Delivery

- Obtain compliance data or confirm available de-sensitization examples.
- Replace the mock test results with a real test output.
- Training, calibration or assessment of the effectiveness of YOLO testing.
- Access to real or near-real entry data.
- Whether or not to achieve `forecast_30m` and avoid falsifying forecasts.
- Determines whether to be an administrator to handle the closed loop or, if so, to define the backend field.
- Prepare final Demo screenshots, videos and speeches.

## 8. Team Roles and Individual Contributions

The following structure could be used in the report, but the final content would have to be a team review:

- Yuhang Zhou: Specific roles and deliverables to be identified.
- Mingze Li: Specific roles and deliverables to be identified.
- Yujie Zhu: Specific roles and deliverables to be identified.
- Course teacher/ mentor support: demand boundaries, data compliance and technical route guidance.

The contribution sheet template is available at `docs/contribution_table_template.md`.

## 9. AI / Tool-use Disclosure

- Use ChatGPT / Codex to discuss, document, code generation, test generation, and dashboard restructuring proposals.
- AI Output has been manually reviewed, cell tested, compiled and examined, health check and forbidden item search.
- Team does not consider AI output directly as unverified fact.
- A draft of the disclosure is available at `docs/ai_tool_use_disclosure.md`.
