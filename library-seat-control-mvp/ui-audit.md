# Library seat dashboard UI audit

> Historical review, June 25, 2026. The findings describe the midterm prototype. See the [application README](README.md) for the current dashboard and the [refactor proposal](ui-refactor-plan.md) for the changes proposed after this review.

The midterm dashboard showed students and administrators the same page. It presented simulated counts without a source label, used plausible defaults for missing values, and showed seats in a grid unrelated to their physical positions. The highest priorities were to label simulated data, separate the two audiences, and give each seat a location on a map.

## Scope and method

The review covered `src/dashboard/app.py`, `docs/PRD.md`, `docs/TECH.md`, `INTEGRATION.md`, `output/*.json`, the JSON and CSV examples under `src/data/`, and the draft schema in `library_schema_fixed.sql`.

- The local project directory had no Git repository at the time. The review added this document and left the dashboard code unchanged.
- The command `curl -I http://localhost:8501` returned `HTTP/1.1 200 OK`. This confirmed that the Streamlit service responded.
- Browser automation could not connect in the review environment. The audit therefore relied on the source code, local JSON outputs, and service health check. The team could not verify the rendered page in a browser.
- The dashboard had a single page, `Library Seat Dashboard`, launched with `streamlit run src/dashboard/app.py`.

## What each audience could learn

Students could see the number of free and occupied seats, the library headcount, capacity, crowding level, and the status of individual seats. The page gave them no way to tell whether the data were live, locate a seat on a floor plan, or open seat details. Only Zone A was represented in the sample data. There was no regional summary or 30-minute forecast.

Administrators could see the number of seats flagged for suspected seat holding, person and object detection flags, and the time an object had been unattended. They had no separate queue, review status, priority order, object summary, or way to locate a flagged seat from a list. The prototype lacked actions to confirm, dismiss, or defer a case and had no action log or record of outcomes.

## Component findings

### Header and refresh controls

| Component | Finding | Recommendation |
|---|---|---|
| Page title | The hard-coded English title `Library Seat Dashboard` did not identify the audience. | Add distinct student and administrator headings and localize the labels. |
| Auto-refresh | The sidebar toggle `Auto-refresh every five seconds` used `time.sleep(5)` and `st.rerun()`. Students could easily miss it. | Keep the control and make the refresh state visible. |
| Last update | The caption used `output/seat_status.json.updated_at`. Seat status and crowding could have different timestamps. | Show both update times and identify the data source. |

### Seat counts

The four metrics read `summary` in `output/seat_status.json`.

| Label and field | Finding | Recommendation |
|---|---|---|
| Available · `FREE` | Students could see a count without a unit or data-source label. | Keep the count and label it in seats. |
| In use · `OCCUPIED` | The dashboard did not distinguish a count from an occupancy rate. | Label the count in seats and define any percentage separately. |
| Unattended belongings · `POSSIBLY_OCCUPIED` | The label did not explain the time threshold. | Clarify the rule for administrators and decide how much of this information students need. |
| Suspected seat holding · `SUSPICIOUS` | The count exposed a review decision to students while giving administrators no case details. | Put the review queue in the administrator view. |

The count logic omitted `UNAVAILABLE`. The team needed to decide when to support unavailable seats and how to account for them in occupancy calculations.

### Filters, seat display, and details

| Component | Finding | Recommendation |
|---|---|---|
| Seat status heading | The heading clearly identified the section. | Keep it. |
| Floor selector | Options came from `seats[].floor`. The selector still showed `All` for an empty list and offered no zone filter. | Derive floor and zone choices from available seats. Handle empty data explicitly. |
| Seat cards | `render_seat_grid` placed one card per `seat_id` in four columns. The grid ignored physical coordinates and offered no detail view. | Draw polygons from the seat configuration and let users select a seat. |
| Status badges | The page displayed raw English values from `seats[].status`. Colors came from `STATUS_COLORS`. There was no legend or support for `UNAVAILABLE`. | Use readable labels, a legend, and explicit handling for missing or unknown states. |
| Person and item flags | `Person: 0/1 · Item: 0/1` exposed `has_person` and `has_object` to both audiences. | Reserve these indicators for administrators. Keep images and identifying information out of the dashboard. |
| Unattended time | `object_unattended_minutes` helped administrators prioritize cases. Students could misinterpret the duration. | Move elapsed time to the administrator view. |
| Empty state | The message instructed users to run `python3 -m src.main --mock`. | Keep development commands in the setup guide. Distinguish an empty list from a failed read. |

### Library occupancy

| Component | Finding | Recommendation |
|---|---|---|
| Library occupancy level | The heading helped students decide whether to visit. | Keep it. |
| Current | `latest.total_in_library` came from simulated gate counts. It lacked units and a simulation label. | Label the value in people and identify its source. |
| Capacity | The command-line capacity defaulted to 220. A missing JSON capacity became 1. | Label total library capacity clearly. Suppress calculations when capacity is absent or invalid. |
| Crowding | `latest.crowd_level` showed `low`, `medium`, or `high` without explaining the thresholds. | Reconcile the threshold definitions below and explain the labels. |
| History | The line chart plotted `history[].total_in_library` against `recorded_at`. Data dated June 23, 2026 appeared alongside a June 25 update time. | Keep one chart with a title, time range, axes, units, and legend. Distinguish observed history from any future projection. |

## Data sources and integration gaps

| Source | Use at the time of review | Limitation |
|---|---|---|
| `output/seat_status.json` | The local pipeline supplied `updated_at`, `summary`, and `seats[]`. | Repeated mock runs could accumulate unattended minutes. The UI did not disclose the simulation. |
| `output/crowd_status.json` | `capacity`, `latest`, and `history` supplied the occupancy cards and chart. | The file contained simulated history and no forecast. |
| `src/data/seats.json` | The pipeline read `seat_id`, `floor`, `zone`, `camera_id`, and `polygon`. | The dashboard did not read the sample geometry directly. |
| `src/data/gate_flow.csv` | The pipeline accumulated entries and exits by `recorded_at`. | The UI did not show the period covered by the simulated records. |
| `INTEGRATION.md` | The proposed API included `/api/floor/{floor_id}/seats`, `/api/crowding`, and `/api/suspects`. | The reviewed dashboard read local JSON directly. A shared adapter would simplify later integration. |
| `library_schema_fixed.sql` | The draft schema included `seat_config`, `seat_status_log`, `gate_log`, and sample records. | The database states and uppercase JSON status values needed a mapping. |

## Definitions to reconcile

- **Seat state.** A person indicated `OCCUPIED`. An unattended item could trigger `SUSPICIOUS` once it reached the time threshold. An empty seat was `FREE`. These rules broadly matched the product and technical documents.
- **Duration.** The code and documents used `object_unattended_minutes`, `suspect_duration`, and `suspect_min` for related values. The adapter should normalize these names and verify the units.
- **Headcount.** The running sum of `enter_count - exit_count` corresponded to `gate_log.total_in_library` in SQL and `current_num` in the proposed API.
- **Crowding.** The prototype used low below 40%, medium from 40% to below 75%, and high from 75% upward. The integration notes described thresholds at 50%, 75%, and 90%, with a fourth category for a full library. The boundary at 90% needed clarification.
- **Seat usage.** The requested rate, `occupied_seats / (total_seats - unavailable_seats)`, was absent.
- **Forecast.** The data contained no 30-minute projection. The UI should say when a forecast is unavailable.

## Checks for misleading content

The audit found no AI score, system performance or health figures, server status, active-user count, satisfaction score, efficiency claim, unsupported growth rate, or average model confidence. It found no calls to `Math.random`, `random`, `randint`, or `uniform` to generate dashboard figures.

The only chart showed occupancy history. No decorative pie or radar charts appeared. The unattended-item and suspected-seat cards had a clear use for administrators, but their value to students remained uncertain. The more immediate risk was that missing data could appear as a headcount of 0, capacity of 1, or low crowding.

## Recommended next steps

1. Document the changes in `ui-refactor-plan.md` before modifying the code. Keep Streamlit and use tabs to separate the two audiences.
2. Identify all mock results and show explicit empty or error states. Retain the useful counts and refresh controls. No operational component needed immediate removal.
3. Replace the card grid with a map based on seat polygons. Provide a floor and zone summary and a way to inspect a selected seat.
4. Show a single labeled history chart and indicate when forecasts are unavailable.
5. Give administrators a separate review queue. Decide whether a local simulation of review actions is appropriate or whether those actions should wait for persistent backend support.
6. Agree on the crowding thresholds, student-facing status labels, timing of `UNAVAILABLE` support, and when to connect the live API.
