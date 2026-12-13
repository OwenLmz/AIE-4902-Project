# Midterm screenshot and video checklist

> Historical instructions · 2026-06-26. See the [application README](../../README.md) for the current dashboard and startup command.

The midterm environment did not capture screenshots automatically. The team planned to record the running prototype in a local browser. Use actual captures and leave missing evidence marked as pending.

## 1. Prepare the dashboard

From `library-seat-control-mvp/`, start the midterm version of Streamlit.

```bash
streamlit run src/dashboard/app.py
```

Check that the page clearly labels the data as simulated and explains that the team uses it to validate the prototype.

Before capturing the screen, check that it excludes all of the following.

- Original camera images and surveillance screenshots.
- Names, student IDs, campus card numbers and other personal identifiers.
- Buttons for confirming a seat violation, marking a false positive or deferring a decision.
- Unsupported workflow fields such as `processing_status`, `action_result`, `operator` and `admin_note`.

## 2. Capture the screens

Save the screenshots under `docs/evidence/screenshots/`.

### Student view

| Filename | Include in the frame |
| --- | --- |
| `student_summary.png` | Data source, current occupancy and capacity, free seat count, crowding level and forecast availability |
| `student_area_overview.png` | Floor and zone summaries |
| `student_seat_layout.png` | Polygon seat map |
| `student_seat_detail.png` | Details of the selected seat (optional) |
| `student_crowd_trend.png` | Occupancy over time |

### Administrator view

| Filename | Include in the frame |
| --- | --- |
| `admin_summary.png` | Administrator overview |
| `admin_anomaly_table.png` | List of flagged seats |
| `admin_seat_highlight.png` | Selected seat highlighted on the map |
| `admin_anomaly_detail.png` | Details of the flagged seat |

## 3. Record the walkthrough

Save the recording as `docs/evidence/dashboard_walkthrough.mp4`.

1. Open the dashboard in the student view. Point out the simulated data notice.
2. Explain the summary metrics and compare the floor and zone totals.
3. Choose a floor and zone, show the polygon map and select a seat to inspect its details.
4. Show how occupancy changes over time.
5. Switch to the administrator view and summarize the flagged seats.
6. Select one flagged seat, locate it on the map and open its details.
7. Explain what data the dashboard displays, how it protects student privacy and which actions administrators can take.

## 4. Suggested narration

> This course prototype uses simulated data to show seat availability and library occupancy over time. The map shows seat outlines without displaying camera images. The dashboard does not identify students by name, student ID or campus card number. Administrators can inspect flagged seats and find them on the map. The prototype does not let them confirm a violation or mark a false positive.
