# Midterm evidence index

> Historical record · 2026-06-26. See the [application README](../../README.md) for the current implementation and setup instructions.

This index maps report chapters to the material available at the midterm review. Paths in code spans are relative to `library-seat-control-mvp/`. Sections 4 and 5 list the captures still needed at the time of the review.

## 1. Project documents

| Document | Path or reference | Chapters | What it covers |
| --- | --- | --- | --- |
| Product requirements | `docs/PRD.md` | 1, 2, 4 | Goals, scope and acceptance criteria |
| Technical notes | `docs/TECH.md` | 3, 4, 5 | Design and instructions for running the prototype |
| Data request and integration notes | `Smart Campus Data Request` (internal, omitted from this repository), `INTEGRATION.md` | 1, 6, 7 | Data needs and integration plans for the team submission |
| UI audit | `ui-audit.md` | 4, 5 | Dashboard issues and suggested improvements |
| UI refactoring plan | `ui-refactor-plan.md` | 4, 7 | Scope and implementation sequence |
| Administrator view checks | `step3a-verification.md` (referenced at midterm, absent from this checkout) | 4, 5 | Individual checks for Step 3A |
| [Dashboard acceptance report](../frontend_acceptance_report.md) | `docs/frontend_acceptance_report.md` | 5, 6 | Results of the midterm review |
| [Midterm evidence package](../midterm_evidence_package.md) | `docs/midterm_evidence_package.md` | 5, 7 | Suggested evidence for each module, including screenshots and video |
| Git checklist | `docs/git_safety_checklist.md` | 5, 6 | Review of sensitive files before submission |
| Application guide | `README.md` | 3, 4, 5 | Project overview, setup and privacy limits |
| [AI and tool use](../ai_tool_use_disclosure.md) | `docs/ai_tool_use_disclosure.md` | 9 | Tools used by the team and how the team checked the results |

## 2. Implementation

| Component | Path | Chapters | What to look for |
| --- | --- | --- | --- |
| Dashboard entry point | `src/dashboard/app.py` | 3, 4 | Page title, tabs, refresh controls and data loading |
| Data provider | `src/dashboard/data_provider.py` | 3, 4, 5 | Field mapping, validation, errors and warnings |
| Labels and colors | `src/dashboard/styles.py` | 3, 4 | Chinese seat status labels and crowding levels |
| Page components | `src/dashboard/components.py` | 3, 4, 5 | Student and administrator views, summaries and trends |
| Seat layout | `src/dashboard/seat_layout.py` | 3, 4, 5 | SVG polygons, grouping by `camera_id` and seat highlighting |
| Detection | `src/detection/yolo_detector.py` | 3, 4 | YOLO and mock detections |
| Seat mapping | `src/seat_mapping/mapper.py` | 3, 4 | Matching detection boxes to seat IDs |
| State machine | `src/state_machine/rules.py` | 3, 4 | Seat status rules |
| Occupancy estimates | `src/utils/crowding.py` | 3, 4 | Baseline crowding calculation |
| Tests | `tests/` | 5 | Automated checks |

## 3. Recorded checks

| Check | Command | Midterm result | Chapter |
| --- | --- | --- | --- |
| Unit tests | `python3 -m unittest discover` | All 50 tests passed | 5 |
| Compilation | `python3 -m py_compile src/dashboard/app.py src/dashboard/data_provider.py src/dashboard/components.py src/dashboard/styles.py src/dashboard/seat_layout.py` | Passed | 5 |
| Streamlit health check | `curl -I http://localhost:8501` | `HTTP/1.1 200 OK` | 5 |

The [final midterm check](../final_midterm_check.md) records the command outputs.

## 4. Planned screenshots

The team planned to save the following Chapter 5 screenshots in `docs/evidence/screenshots/`.

| Filename | Content |
| --- | --- |
| `student_summary.png` | Data source and headline metrics in the student view |
| `student_area_overview.png` | Floor and zone summaries |
| `student_seat_layout.png` | Polygon seat map |
| `student_crowd_trend.png` | Occupancy trend |
| `student_seat_detail.png` | Optional student view of a single seat |
| `admin_summary.png` | Administrator overview |
| `admin_anomaly_table.png` | List of flagged seats |
| `admin_seat_highlight.png` | Selected seat highlighted on the map |
| `admin_anomaly_detail.png` | Details of the flagged seat |

## 5. Planned walkthrough

Chapter 5 also called for a recording of the student and administrator views, `docs/evidence/dashboard_walkthrough.mp4`. The [capture checklist](manual_capture_checklist.md) describes the sequence.

## 6. Handling evidence

- Label all mock data as simulated. The prototype had no live connection to campus systems.
- Exclude raw camera footage, real entry logs, personal identifiers, credentials and model weights from the evidence package.
- Verify individual contributions with the team before including them in the final report.
