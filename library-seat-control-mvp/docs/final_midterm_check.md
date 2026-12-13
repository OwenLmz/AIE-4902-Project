# Final midterm verification

> Historical record · 2026-06-26. See the [application README](../README.md) for the current setup and tests.

This check recorded the working state of the dashboard before the midterm submission. The team made no changes to features, application code, `output/`, `src/data/`, the seat state machine or the database schema during verification.

## 1. Unit tests

```bash
python3 -m unittest discover
```

```text
Ran 50 tests in 0.004s
OK
```

## 2. Compilation check

```bash
python3 -m py_compile src/dashboard/app.py src/dashboard/data_provider.py src/dashboard/components.py src/dashboard/styles.py src/dashboard/seat_layout.py
```

All five files compiled without errors.

## 3. Streamlit health check

```bash
curl -I http://localhost:8501
```

The local service responded successfully.

```text
HTTP/1.1 200 OK
server: uvicorn
content-type: text/html; charset=utf-8
```

## 4. Screenshots and walkthrough

The verification process did not generate screenshots or video. The following files were still pending manual capture at the time of the check. The [capture checklist](evidence/manual_capture_checklist.md) describes how to record the running prototype.

- `docs/evidence/screenshots/student_summary.png`
- `docs/evidence/screenshots/student_area_overview.png`
- `docs/evidence/screenshots/student_seat_layout.png`
- `docs/evidence/screenshots/student_crowd_trend.png`
- `docs/evidence/screenshots/admin_summary.png`
- `docs/evidence/screenshots/admin_anomaly_table.png`
- `docs/evidence/screenshots/admin_seat_highlight.png`
- `docs/evidence/screenshots/admin_anomaly_detail.png`
- `docs/evidence/dashboard_walkthrough.mp4`

## 5. Midterm submission checklist

- Exclude `output/`, raw footage, real camera frames, actual entry records, personal data, credentials and model weights from the midterm submission.
- Stage the reviewed files individually. Avoid `git add .`.
- Confirm each member's contribution with the team before including the table in the formal report.
- Identify the dashboard data as simulated. The midterm prototype had no connection to a live campus system.
