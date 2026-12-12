# Final Midterm Check

Date: 2026-06-26

This check is used to freeze the operational status of midterm before submission. No new functionality has been developed at this stage, no business code has been changed, no changes have been made to `output/`, `src/data/`, AI status machine or database structure.

## 1. Unit Test

Run command:

```bash
python3 -m unittest discover
```

Results:

```text
Ran 50 tests in 0.004s
OK
```

Conclusion: adopted.

## 2. Compiler check

Run command:

```bash
python3 -m py_compile src/dashboard/app.py src/dashboard/data_provider.py src/dashboard/components.py src/dashboard/styles.py src/dashboard/seat_layout.py
```

Result: No error output.

Conclusion: adopted.

## 3. Streamlit Health Examination

Run command:

```bash
curl -I http://localhost:8501
```

Summary of results:

```text
HTTP/1.1 200 OK
server: uvicorn
content-type: text/html; charset=utf-8
```

Conclusion: The current local Streadlit service is accessible.

## 4. Screenshot & Record Status

There is currently no automatic creation of a screenshot or video, nor is there any forgery of a screenshot.

To be supplemented by manual:

- `docs/evidence/screenshots/student_summary.png`
- `docs/evidence/screenshots/student_area_overview.png`
- `docs/evidence/screenshots/student_seat_layout.png`
- `docs/evidence/screenshots/student_crowd_trend.png`
- `docs/evidence/screenshots/admin_summary.png`
- `docs/evidence/screenshots/admin_anomaly_table.png`
- `docs/evidence/screenshots/admin_seat_highlight.png`
- `docs/evidence/screenshots/admin_anomaly_detail.png`
- `docs/evidence/dashboard_walkthrough.mp4`

The list of operations is as follows:

- `docs/evidence/manual_capture_checklist.md`

## 5. Synchronising folder

- Do not submit `output/`.
- Do not submit raw video, real video images, real entries records, personal data, keys or model weights.
- Do not execute `git add.`.
- The contribution form requires team communication before entering the official report.
- The current Dashboard uses mock/ example data and should not be described as having access to a real school system.
