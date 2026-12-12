# Dashboard receiving and inspection report

Date of acceptance: 2026-06-26

## 1. Current Dashboard Page Structure

The current entrance to Streamlit dashboard is `src/dashboard/app.py`.

- Page title: Library Seat Management System
- Data source hint: simulated data, only for prototype validation
- Sidebar: 5 seconds to automatically refresh switches
- Page tab:
  - Student View
  - Administrator View

Page data are uniformly read and standardized by `src/dashboard.data_provider.load_dashboard_data()` and `app.py` only for page assembly.

## 2. Student view enabled

The student view is organized by `render_student_view()` in `src/dashboard/components.py` and contains:

- Data Source State: Shows "simulated data " only for prototype validation.
- Seat data update time, occupancy data update time, automatic refreshing status.
- Core indicators:
  - Current number of persons/total library capacity;
  - Number of currently vacant seats;
  - (a) Current overcrowding levels;
  - For the future 30 minute trend, the "projected data are not available for the time being" is shown when missing.
- Floor and regional overview:
  - Press `floor + zone` for aggregation;
  - Showing idle, active, temporarily unavailable, retired Seat holding, unusable quantities;
  - (a) Excludes `UNAVAILABLE` from the calculation of the available rate;
  - Displays a clear empty state when no effective capacity is available, not divided by zero.
- floor / Area Filter Entry:
  - Only floor and regions in available seating data are used;
  - Regional options are updated dynamically with changes in floor.
- Polygon seat layout:
  - Grouped by `floor + zone + camera_id`;
  - Do not mix different camera coordinates;
  - Displays `seat_id` and status Chinese names;
  - Displays status legends;
  - Do not display original camera images;
  - Do not display the original polygon coordinates.
- ⁇   ⁇   ⁇   ⁇
  - It is entitled “Library ocupancy trends”;
  - (a) Show a description of the axis, the number of units, the legend and the time frame for data;
  - Do not generate random prediction lines;
  - There are no `forecast_30m` displays "Future 30 minutes projection data are not available for the time being".
- Simple list preview:
  - Show only student-end visible fields;
  - Do not display `has_person`, `has_object`, `unattended_minutes`, model confidence or polygon coordinates.

## 3. Administrator view enabled

The administrator view is organized by `render_admin_view()` in `src/dashboard/components.py` and is currently the " View and Position" base version, which contains:

- Page status area:
  - Title: Library seat management view;
  - (a) Data source: simulated data, only for prototype validation;
  - Seat data update time or " seating data not available ";
  - Automatically refreshs the status.
- Management overview:
  - Amounts not available for the time being;
  - Number of spected Seat holding;
  - Current actual seating usage;
  - Unusual maximum area.
- Unusual list of seats:
  - Only `POSSIBLY_OCCUPIED` and `SUSPICIOUS`;
  - Fields include seat numbers, floor, areas, camera perspectives, current status, detection of persons, detection of objects, duration of unattended belongings, final update;
  - In the absence of anomalies, show “no abnormal seats”.
- Anomalous seat selection:
  - Administrators can choose an abnormal seat.
- Polygon position map:
  - Filter by `floor + zone + camera_id` of the selected seat;
  - Reuse `src/dashboard/seat_layout.py`;
  - Highlight selected seats;
  - Do not display original camera images or polygon coordinates.
- Unusual seating details:
  - Seat number;
  - I don't know what you're talking about.
  - (a) Regions;
  - Camera perspective;
  - Current status;
  - Whether a person has been detected;
  - (b) Whether articles have been detected;
  - The duration of unattended belongings;
  - Last update.

## 4. Clarify Unrealised Functions

At this stage, the following elements are not achieved:

- Administrator confirms seat holding buttons;
- (a) Mark the misjudgement button;
- Retention of the buttons;
- (b) Administrator processing status;
- Operations logs;
- Real API access;
- Real video displays;
- Personal identification;
- Production level system;
- Restructured database.

## 5. Description of data sources

Current Dashboard uses local JSON / CSV simulated data:

- Seat status: `output/seat_status.json`
- ccupancy state: `output/crowd_status.json`
- Seat polygon with supplementary layout: `src/data/seats.json`
- Simulate intestry data: `src/data/gate_flow.csv`

The page is displayed after the `data_provider.py` unified field model and does not duplicate the logic of the old field compatibility on the UI level.

## 6. Mock Data Description

Current project validates end-to-end links with mock data:

Image detection - > seat map - > status machine - > occupancy statistics - > Streamlit dashboard.

Mock data are used only for prototype validation, do not represent real library data and do not contain real personal identity information.

## 7. Statement of privacy protection

Currently, Dashboard has observed the following privacy boundaries:

- Do not display original camera images;
- Do not show real surveillance screenshots;
- (b) Not display personal identity information such as name, school number, school card number, etc.;
- Do not display model confidence;
- No real video is uploaded or requested;
- Do not access realentry data records;
- Do not read the key or `.env` file.

## 8. Ban Check Results

Perform a risk word search for `src/dashboard`. The following UI functions or fields were not found:

- `Math.random`
- `random`
- `randint`
- `uniform`
- `processing_status`
- `action_result`
- `action_time`
- `operator`
- `admin_note`
- Confirming
- Tag Error
- Not yet.
- Original Image
- Camera original
- Name
- School No.
- School card number.
- AI Score
- System Performance
- Active Users
- Server Status

Some of the risk words appear only in historical audit documents, in reconstructing plan documents, or in negative test assertions, and are not UI functions.

## 9. Test Run Results

Run command:

```bash
python3 -m unittest discover
```

Results:

```text
Ran 50 tests in 0.005s
OK
```

## 10. Compile check results

Run command:

```bash
python3 -m py_compile src/dashboard/app.py src/dashboard/data_provider.py src/dashboard/components.py src/dashboard/styles.py src/dashboard/seat_layout.py
```

Result: Adopted, no errors in compilation.

## 11. Streamlit Service Check Results

Service inspection orders:

```bash
curl -I http://localhost:8501
```

Results:

```text
HTTP/1.1 200 OK
```

## 12. Current Limit

- The current data is still mock data without access to real cameras, realentry dates and real backend API.
- The current administrator view only supports viewing and positioning and does not support processing closed loops.
- Currently dashboard does not do user login, permission control and audit logs.
- The current `forecast_30m` is missing only to show no tips and no false forecasts.
- At present, there is no guarantee of a high co-existence, stability and security of deployment in the production environment.

## 13. Follow-up recommendations

- A set of manual screenshots and videos was added to the file.
- If it is necessary for the administrator to handle the closed loop, the back end persistent field should be defined before the button is achieved.
- Consistency with image algorithms `camera_id`, `seat_id` and polygon coordinates.
- The data builder confirmed the mock data with the follow-up data warehouse field mapping.
