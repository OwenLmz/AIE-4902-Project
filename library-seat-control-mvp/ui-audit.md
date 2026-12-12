# Library Seat Management System Audit UI

> Historical audit of the midterm dashboard. Its observations describe the version reviewed on June 25, 2026, not the final implementation.

Audit date: 2026-06-25
Audit scope: Current Streamlit dashboard `src/dashboard/app.py`, project documents `docs/PRD.md`, `docs/TECH.md`, `INTEGRATION.md`, local output data `output/*.json`, sample configuration `src/data/*.json|csv`, database draft `library_schema_fixed.sql`.

## 0. Audit implementation

- The current project is not the Git repository and only this audit document has been added at this stage, without modification of the dashboard code.
- The current dashboard service is confirmed to be accessible: `curl -I http://localhost:8501` returns `HTTP/1.1 200 OK`.
- The browser automation tool was not connected to the operating environment metadata limit, so the page component was audited item by item according to Streamlit source code, running service health check and output JSON.
- Currently, dashboard has not found random business data generation such as `Math.random`, `random`, `randint` and `uniform`.
- Currently, dashboard has only one page: `Library Seat Dashboard` and does not split the student and administrator sides.

## 1. All Current Pages

| Page | Documentation | Route/start mode | Current User Positioning | Data sources | Conclusions |
|---|---|---|---|---|---|
| Library Seat Management Dashboard | `src/dashboard/app.py` | `streamlit run src/dashboard/app.py` | Mixed student and administrator sides | `output/seat_status.json`, `output/crowd_status.json` | Modify |

## 2. Page-level questions

| Issue item | Current situation | Impact | Conclusions |
|---|---|---|---|
| students and administrators mixed information | The same page displays available seats, occupancy congestion, suspected seat holding numbers, cumulative numbers of unattended belongings | Students may see information about the judgement of the administrator; administrators lack a list of operational anomalies | Modify |
| Data status not indicated | The page does not show "real time data / simulated data / data not available" | Currently `output` is mostly from mock pipeline, and users may misperceive real production data | Modify |
| API Source Missing | Dashboard directly reads local JSON, without calling `/api/floor/{floor_id}/seats`, `/api/crowding` etc. | Inconsistent with the definition of the integration notes, the subsequent replacement of the real backend needs to recreate the data layer | To be confirmed |
| Empty data and error status incomplete | hint when seat data is missing; default 0, 1, low when data is missing | Numbers of false meanings that may be displayed in error or absence of data | Modify |
| The seat layout is not adequate | Using the 4 column card grid, not a real polygon/ ROI-based seat layout | Students can't understand seat space, and administrators can't locate abnormal seats. | Modify |
| Trends chart information is incomplete | Only the number of people in the Hall, untitled units, legends, time frames, projection boundaries | Unsatisfactory decision-making requirements for occupancy trends | Modify |
| State count incomplete | Support only `FREE`, `OCCUPIED`, `POSSIBLY_OCCUPIED`, `SUSPICIOUS`, unprocessed `UNAVAILABLE` | Incomplete seating requirements with no subsequent availability | Modify |

## 3. Component audit details

### 3.1 Page Title Area

| Component | Type | Current Presentation | Data sources | For users | Decision-making/operational value | Problem | Conclusions |
|---|---|---|---|---|---|---|---|
| Page Title | Text | `Library Seat Dashboard` | Hard-coded, `src/dashboard/app.py` | Mixed students, administrators | Informing Page Theme | There is no distinction between students/administrators; English Dashboard is not fully operational for ordinary students | Modify |
| Auto Refresh Switches | Sidebar toggle | `Auto-refresh every five seconds` | hard-coding controls; refreshing logic `time.sleep(5)` + `st.rerun()` | Students, administrators | Control Page Refresh | Business value; but not necessarily visible to students in sidebars; lack of recent updates | Reservations |
| Update Time | caption | `Seat status updated: {updated_at}` | `output/seat_status.json.updated_at` | Students, administrators | Shows when the data was last updated. | Show only seat update time, do not show occupancy update time; no data is specified as mock/simulation/real | Modify |

### 3.2 Core seating indicator area

| Component | Type | Current Presentation | Data sources | For users | Decision-making/operational value | Problem | Conclusions |
|---|---|---|---|---|---|---|---|
| Free | metric | `Available` Number | `output/seat_status.json.summary.FREE` | Students | See whether seats are available. | Value; however, the unit should be specified as “seat”; currently unmarked from mock results | Keep and modify |
| In use | metric | `In use` Number | `output/seat_status.json.summary.OCCUPIED` | Students, administrators | Assessing seating | Value; no distinction between occupancy rate and quantity; unit missing | Keep and modify |
| Unattended belongings | metric | `Unattended belongings` Number | `output/seat_status.json.summary.POSSIBLY_OCCUPIED` | Primarily for administrators; may be relevant to students | It's a potential anomaly. | Whether the student end should be shown for confirmation; name is friendly but no threshold statement is available | To be confirmed |
| Suspected seat holding | metric | `Suspected seat holding` Number | `output/seat_status.json.summary.SUSPICIOUS` | Administrators | Ad hoc scale for pending disposal | Student-side displays may result in management information disclosure; the administrator needs to be processed/operating fields, not currently available | Modify |

### 3.3 floor filtering and seating area

| Component | Type | Current Presentation | Data sources | For users | Decision-making/operational value | Problem | Conclusions |
|---|---|---|---|---|---|---|---|
| Block Title | Text | `Seat status` | Hard-coded | Students, administrators | Guide the viewing seats | Clear name. | Reservations |
| floor filter | selectbox | `All` + floor list | `output/seat_status.json.seats[].floor` | Students, administrators | Filter the view by floor. | Only floor, no area filter; still display `All` when empty | Modify |
| Seat Card Grid | Card | Every Seat_id one card | `output/seat_status.json.seats[]` | Students, administrators | View the status of each seat | Not seat layout; no click details; no polygon coordinates; 4 column layouts are not related to real space | Modify |
| Seat status badge | Text/Colour | `FREE/OCCUPIED/POSSIBLY_OCCUPIED/SUSPICIOUS` | `seats[].status`, colour from hard code `STATUS_COLORS` | Students, administrators | Quick Identification Status | Direct display of a list in English, where students understand the cost; do not cover `UNAVAILABLE`; colour is not indicated on page | Modify |
| Human/material markings | Text | `Person: 0/1 · Item: 0/1` | `seats[].has_person`, `seats[].has_object` | Administrators | Based on the state of the judgement | Students should not display too many test details; but without face/personal information, administrators are valuable | To be confirmed |
| Accumulation of unattended belongings | Text | `Unattended for N minutes` | `seats[].object_unattended_minutes` | Primarily for administrators; may be relevant to students | Adjudication of whether the threshold of suspected seat holding has been reached | Student demonstrations that may lead to misunderstandings; administrator applications for ranking and prioritization | Modify |
| Empty seating hint | info | `No seat data yet. Run python3 -m src.main --mock first.` | empty data branch;script code | Developer | Guide local development | Unsuitable for real users; exposure development commands; absence of “no data/interface anomalies” distinction | Modify |

### 3.4 Overcrowding area

| Component | Type | Current Presentation | Data sources | For users | Decision-making/operational value | Problem | Conclusions |
|---|---|---|---|---|---|---|---|
| Block Title | Text | `Library occupancy level` | Hard-coded | Students | To see if you're going to the library. | Business value | Reservations |
| Current number of people in the premises | metric | Current | `output/crowd_status.json.latest.total_in_library` | Students | To determine the current level of overcrowding | value; units missing; currently calculated by simulating CSV scroll, page not marked | Keep and modify |
| Capacity baseline | metric | Capacity | `output/crowd_status.json.capacity`, default from CLI parameter 220 | Students | Number of people judged relative to capacity | The name "volume baseline" is not as clear as "library total capacity"; if JSON is missing default 1, it is misleading | Modify |
| Congested Level | metric | `low/medium/high` | `output/crowd_status.json.latest.crowd_level` | Students | Quick determination of overcrowding | English enumerator unexplained; formulae not shown; current threshold not consistent with integration notes | Modify |
| Occupancy history | line chart | Number of persons in the library | `output/crowd_status.json.history[].recorded_at`, `total_in_library` | Students | Diagnosis of short-term trends | No title, unit, legend, time frame; no future 30 minutes projection; current data date 2026-06-23, page update time 2026-06-25, easily confused | Modify |

## 4. Audit of data sources

| Data Files/Definitions | Current use | Fields | Real data? | Was it simulated data? | Problem |
|---|---|---|---|---|---|
| `output/seat_status.json` | Dashboard Seat Indicator, Seat Card, Floor filtering | `updated_at`, `summary`, `seats[]` | Yes | Yes, from mock test or local pipeline | Page does not show 'simulated data '; `object_unattended_minutes` accumulated due to multiple running of local commands |
| `output/crowd_status.json` | Dashboard occupancy indicators and contour charts | `capacity`, `latest`, `history` | Yes | Yes, from `src/data/gate_flow.csv` | Page does not show "simulated data "; projection field is missing |
| `src/data/seats.json` | Pipeline seating configuration input, Dashboard is currently not read directly | `seat_id`, `floor`, `zone`, `camera_id`, `polygon` | Yes | Yes, Example Configuration | dashboard does not draw layout with polygon |
| `src/data/gate_flow.csv` | Statistical input | `recorded_at`, `enter_count`, `exit_count` | Yes | Yes, simulated entry data | page does not disclose data time frames; no projections |
| `INTEGRATION.md` | API Objective Definition | `/api/floor/{floor_id}/seats`, `/api/crowding`, `/api/suspects` etc. | Document Definition | Yes | Currently no actual API achieved, Dashboard not called |
| `library_schema_fixed.sql` | Draft data warehouse | `seat_config`, `seat_status_log`, `gate_log` etc. | Draft | With Example Data | There is a map difference with MVP JSON uppercase count |

## 5. Non-operational or high-risk content checks

| Checkpoint | Existing | Annotations | Conclusions |
|---|---:|---|---|
| AI Score | Yes | Not found | It's not. |
| System Performance | Yes | Not found | It's not. |
| Active Users | Yes | Not found | It's not. |
| Server Status | Yes | Not found | It's not. |
| System Health | Yes | Not found | It's not. |
| User satisfaction | Yes | Not found | It's not. |
| Percentage increase in management efficiency | Yes | Not found | It's not. |
| No source/ring/growth rate | Yes | Not found | It's not. |
| Model confidence average for no specified purpose | Yes | dashboard did not show model confidence | It's not. |
| Decorative pie / radar / trend graph | Yes | There's only one historical contour. There's business direction, but the information is incomplete. | Modify |
| Statistical cards generated to fill pages | Part Exists | `Unattended belongings`, `Suspected seat holding` Mixed presentation on single page, need to be confirmed | To be confirmed |
| Random data | Yes | No random function found | It's not. |
| Hard-coded Business Default | Yes. | `capacity` missing default 1, `crowd_level` missing default low, seat status hard encoding | Modify |

## 6. Check for formulae and field consistency

| Indicators | Current formula/source | Project request/document | Coherence | Conclusions |
|---|---|---|---|---|
| Seat Status | Status machine output: `OCCUPIED`; accumulated threshold `SUSPICIOUS`; no person or unitings `FREE` | PRD and Tech are consistent | Basically. | Reservations |
| It's been a long time. | `object_unattended_minutes` / `suspect_duration` | Also `suspect_min` / `suspect_duration` in the document | Field name is not uniform | Modify |
| Current number of people in the premises | `sum(enter_count - exit_count)` scroll calculation | SQL `gate_log.total_in_library`;API document `current_num` | Semantics. Fields have different names. | Modify |
| Congested Level | `<40% low`, `<75% medium`, remaining high | Consequence documents: `<50% low`, `50%-75% medium`, `75%-90% high`, `>90% full` | Inconsistencies | To be confirmed |
| Seat occupancy rate | Current dashboard does not show | Request: `occupied_seats / (total_seats - unavailable_seats)` | Missing | To be confirmed |
| Future 30 minute trend | Not available at present | Student demand to show future 30 minutes or trends | Missing | To be confirmed |

## 7. Audit findings by user role

### Student view

At present, students can see:

- Number of currently vacant seats;
- Number of seats currently in use;
- Current number of persons in the premises;
- Library capacity;
- (b) Congestion levels;
- The current status of each seat.

At present, students do not see or are not clear:

- Whether the data are real-time or simulated;
- Which regions are more likely to find seats and currently have only individual A area data and no regional overview;
- Future 30 min ccupancy trend;
- A map of the location of specific seating spaces;
- (a) Details after clicking on the seat;
- Units, legends, time frames for occupancy charts.

### Administrator view

Current administrator can see:

- Total number of retired seats held;
- Results of human/material tests per seat;
- Cumulative minutes of unattended belongings.

Current administrator cannot see or cannot operate:

- Independent list of suspended seats holding;
- (a) State to be processed;
- Priorities;
- A summary of the items detected;
- Confirming that it holds, marking error, suspension;
- Operating logs or processing results;
- Click on the list to locate the seat.

## 8. Summary of findings on component disposal

| Conclusions | Component |
|---|---|
| Reservations | Automatically refresh switches, occupancy block headings, seating status block headings |
| Keep and modify | Number of idle persons, number of persons in use, number of persons in the current premises |
| Modify | Page title, update time, floor filter, seat card grid, status bagge, empty data hint, capacity baseline, crowding level, historical decorative, displayed size |
| Delete | No business components are currently found to have to be deleted immediately |
| To be confirmed | Whether the student side displays the number of “no objects/suspected Seat holding”; whether the crowding level threshold is based on the MVP formula or the integration notes formula; whether to add `UNAVAILABLE` now; whether to introduce real API at this stage |

## 9. Next stage recommendations not implemented at this stage

- Generates `ui-refactor-plan.md` before changing the code.
- Priority is given to breaking the current single page into a clear " student view " and " administrator view ", which can be done first with Streamlit tabs and without the introduction of a new frame.
- All mock data displays 'simulated data' at the top of the page.
- Change the seating card to a layout based on the seating configuration.
- The trend of occupancy is to retain only one clear contour and to show, in the absence of projections, that “projected data are not available for now”.
- Adds a new file to the administrator's page, but you need to confirm whether you are allowed to simulate a status locally in dashboard, or you have to wait for the backend.

