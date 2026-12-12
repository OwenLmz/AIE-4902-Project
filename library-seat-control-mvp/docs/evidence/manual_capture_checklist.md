# Manual screenshot and video operating list

Date: 2026-06-26

The current environment does not generate automatic screenshots. Please do not falsify the screenshots by hand in the local browser.

## 1. Get ready for the screenshot.

1. Start Streadlit:

```bash
streamlit run src/dashboard/app.py
```

2. The confirmation page displays:

```text
Simulated data, only for prototype authentication
```

3. The confirmation page does not show:

- Original camera images;
- Real surveillance screenshots;
- Name;
- (a) School number;
- School card number;
- Personal identity information;
- Administrator confirms seat holding / mark error / hold-out button;
- False processing fields such as `processing_status`, `action_result`, `operator` and `admin_note`.

## 2. List of screenshots

Screenshot saver directory:

```text
docs/evidence/screenshots/
```

### Student view

1. `student_summary.png`: Core indicator areas, including data sources, current population / capacity, vacant seats, crowding levels, future trend indications.
2. `student_area_overview.png`: floor and regional overview.
3. `student_seat_layout.png`: Polygon seat layout.
4. `student_seat_detail.png`: Details of seats.
5. `student_crowd_trend.png`: trend map of occupancy.

### Administrator view

1. `admin_summary.png`: Management overview.
2. `admin_anomaly_table.png`: The list of abnormal seats.
3. `admin_seat_highlight.png`: Unusual seats are highlighted.
4. `admin_anomaly_detail.png`: Anomalous seat details.

## 3. Video script

Suggested screen file name:

```text
docs/evidence/dashboard_walkthrough.mp4
```

Recording process:

1. Open Dashboard.
2. Show the student view.
3. This indicates that it is currently simulad data.
4. Demonstrate core indicators.
5. Presentation of regional overviews.
6. Select the floor/ area.
7. Displays the Polygon seating chart.
8. Select the seat to see details.
9. Show me the occupancy trend.
10. Switches the administrator view.
11. Show an unusual overview.
12. Select an abnormal seat.
13. Show an abnormally high seat.
14. Shows the unusual details.
15. Indicates that no original images are currently displayed, no personal identification is identified, and no administrator processes buttons are used.

## 4. Video-screened mouth tips

This could be expressed as follows:

```text
The current system is the MVP prototype of the course, Dashboard uses simulad data for validation. The system displays seating status and occupancy trends, does not display the original image of the camera, nor does it recognize names, school numbers or school card numbers. The administrator view currently only supports abnormal viewing and positioning, and does not provide a confirmation Seat holding or miscalculation button.
```
