# Evidence Index

Date: 2026-06-26

This index is used to link the chapter of the Midterm report, code files, test results, screenshots and video evidence.

## 1. Document evidence available

| Evidence | Path | Corresponding report chapter | Annotations |
| --- | --- | --- | --- |
| PRD | `docs/PRD.md` | 1, 2, 4 | Project objectives, scope, acceptance and inspection criteria |
| Technical Note | `docs/TECH.md` | 3, 4, 5 | Technical route, mode of operation |
| Data request / integration instructions | `Smart Campus Data Request (internal, not included)`, `INTEGRATION.md` | 1, 6, 7 | Data needs and integration background, need toteam submission |
| UI Audit | `ui-audit.md` | 4, 5 | Identifying and improving the basis of the dashboard problem |
| UI Reconstruction Scheme | `ui-refactor-plan.md` | 4, 7 | dashboard reframe scope and step-by-step implementation plan |
| Administrator View Validation | `step3a-verification.md` | 4, 5 | Step 3A admin view-by-line validation |
| Dashboard receiving and inspection report | `docs/frontend_acceptance_report.md` | 5, 6 | Current dashboard acceptance results |
| Midterm evidence package | `docs/midterm_evidence_package.md` | 5, 7 | Recommendations for modular evidence, screenshots and videos |
| Git security check | `docs/git_safety_checklist.md` | 5, 6 | Pre-submission sensitive document examination |
| README | `README.md` | 3, 4, 5 | Project description, mode of operation, privacy boundaries |
| AI Usage declaration | `docs/ai_tool_use_disclosure.md` | 9 | AI / tool-use disclosure |

## 2. There's evidence of code.

| Evidence | Path | Corresponding report chapter | Annotations |
| --- | --- | --- | --- |
| Dashboard entrance | `src/dashboard/app.py` | 3, 4 | Page title, tabs, automatic refreshing, data loading |
| Data Harmonization Layer | `src/dashboard/data_provider.py` | 3, 4, 5 | Field Compatibility, Verifying, Errors and Warnings |
| Status Files & Colours | `src/dashboard/styles.py` | 3, 4 | Status Chinese name, congestion level |
| Page Component | `src/dashboard/components.py` | 3, 4, 5 | Student view, administrator view, overview and trends |
| Polygon Seat Chart | `src/dashboard/seat_layout.py` | 3, 4, 5 | SVG seatchart, camera_id Grouping, Highlight |
| Test Layer | `src/detection/yolo_detector.py` | 3, 4 | YOLO / mock testing |
| Seating Map | `src/seat_mapping/mapper.py` | 3, 4 | Detect frame to Seat_id map |
| Status machine | `src/state_machine/rules.py` | 3, 4 | Seating status rules |
| ccupancy statistics | `src/utils/crowding.py` | 3, 4 | crowd baseline |
| Test Directory | `tests/` | 5 | Automatic testing of evidence |

## 3. There's test evidence available.

| Checkpoint | Command | Current Results | Corresponding report chapter |
| --- | --- | --- | --- |
| unittest | `python3 -m unittest discover` | Passed, 50 testes. | 5 |
| py_compile | `python3 -m py_compile src/dashboard/app.py src/dashboard/data_provider.py src/dashboard/components.py src/dashboard/styles.py src/dashboard/seat_layout.py` | Pass. | 5 |
| Streamlit Health Examination | `curl -I http://localhost:8501` | `HTTP/1.1 200 OK` | 5 |

For the final record, see `docs/final_midterm_check.md`.

## 4. To be supplemented by manual

Screenshot saver directory:

`docs/evidence/screenshots/`

| Filename | Contents | Corresponding report chapter |
| --- | --- | --- |
| `student_summary.png` | Student data sources and core indicators | 5 |
| `student_area_overview.png` | Floor and regional overviews | 5 |
| `student_seat_layout.png` | Polygon Seat Layout | 5 |
| `student_crowd_trend.png` | Occupancy trends | 5 |
| `admin_summary.png` | Management overview | 5 |
| `admin_anomaly_table.png` | Unusual list of seats | 5 |
| `admin_seat_highlight.png` | Altruistic seating Highlight | 5 |
| `admin_anomaly_detail.png` | Unusual seating details | 5 |

Optional additions:

- `student_seat_detail.png`: Student seating details.

## 5. To be supplemented by a manual

| Filename | Contents | Corresponding report chapter |
| --- | --- | --- |
| `dashboard_walkthrough.mp4` | Full Dashboard process for student view to administrator view | 5 |

The screen script is available at `docs/evidence/manual_capture_checklist.md`.

## 6. Evidence Use Alarm

- Do not describe mock data as real production data.
- Do not claim to have access to the real school system.
- Do not submit or display original video images, authentic entries records, personal identity information, keys or model weights.
- The contribution forms require team preparation before they are placed in the final report.
