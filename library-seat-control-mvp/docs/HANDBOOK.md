# Library Seat Management System Operations Manual

This guide lists local setup, service checks, tests, and demonstration steps for the course prototype. The dashboard uses Python and Streamlit. See the [application README](../README.md) for the minimal offline demo.

## 1. Enter Project Directory

```bash
cd library-seat-control-mvp
```

Follow-up commands are performed by default under the project root directory.

## 2. Install dependencies

On your first run, install the Python dependencies:

```bash
python3 -m pip install -r requirements.txt
```

The main current dependencies include:

- Streamlit
- pandas
- OpenCV
- Ultralytics YOLOv8

## 3. Prepare Dashboard data

Dashboard read by default:

- `output/seat_status.json`
- `output/crowd_status.json`

If these two documents already exist, the website can be launched directly.

To regenerate mock data, run:

```bash
python3 -m src.main --mock
```

Note:

- This command will modify `output/*.json`.
- The offline state machine can carry forward the length of time a seat has contained unattended belongings.
- Tests do not depend on `output/` and should be based on `tests/fixtures/` or a temporary directory.
- Do not put real surveillance pictures, videos, real entries records or personal data in Git.

## 4. Launch site

FastAPI:

```bash
python3 run_api.py
```

Check API:

```bash
curl http://127.0.0.1:8000/health
curl http://127.0.0.1:8000/api/floor/3/seats
curl http://127.0.0.1:8000/api/crowding
```

Let Streamlit use API data source:

```bash
export DASHBOARD_DATA_SOURCE=api
export DASHBOARD_API_BASE_URL=http://127.0.0.1:8000
```

Windows PowerShell used:

```powershell
$env:DASHBOARD_DATA_SOURCE="api"
$env:DASHBOARD_API_BASE_URL="http://127.0.0.1:8000"
```

Suggests the following commands to start Streamlit:

```bash
python3 -m streamlit run src/dashboard/app.py --server.port 8501 --server.headless true --browser.gatherUsageStats false
```

After starting successfully, the browser opens:

```text
http://localhost:8501
```

Abbreviation can also be used if it is only a daily local run:

```bash
streamlit run src/dashboard/app.py
```

## 5. Check for access to the website

```bash
curl -I http://localhost:8501
```

The following results are seen to illustrate the accessibility of the service:

```text
HTTP/1.1 200 OK
```

## 6. Restart Website

If you change the dashboard style but the browser does not change, you usually need to restart Streamlit.

Search process first:

```bash
pgrep -fl "streamlit run src/dashboard/app.py|python3 -m streamlit"
```

Stop the correspondence process:

```bash
kill <PID>
```

And then reboot:

```bash
python3 -m streamlit run src/dashboard/app.py --server.port 8501 --server.headless true --browser.gatherUsageStats false
```

If you are not sure if the latest style has been refreshed, you can force the browser to refresh the page.

## 7. Dashboard Page Structure

The current dashboard is not a long downstream page, but:

- Top right corner: student mode / administrator mode switch
- Left: functional navigation area
- Right: Current functional content area

Student mode function:

- Overview
- Regional recommendations
- Seat Map
- Occupancy trends

Administrator mode function:

- Management overview
- Anomalous seats.
- Abnormal location.

## 8. I'll run every change.

Run module test:

```bash
python3 -m unittest discover
```

Run Python compilation check:

```bash
python3 -m py_compile src/dashboard/app.py src/dashboard/data_provider.py src/dashboard/components.py src/dashboard/styles.py src/dashboard/seat_layout.py
```

Check the health status of the website:

```bash
curl -I http://localhost:8501
```

Checking for misuse of Streadlit tabs:

```bash
grep -R "st.tabs" src/dashboard || true
```

Checks for error and administrator processing status:

```bash
grep -R "processing_status\|action_result\|operator\|admin_note" src/dashboard tests || true
```

Checks if random data is wrong:

```bash
grep -R "random\|randint\|uniform" src/dashboard tests || true
```

## 9. Check list before presentation

Prior to the demonstration or cut-off, confirm that:

- At the top of the page, displaying 'simulated data. Prototype validation'.
- The right upper corner mode switch is available.
- Left function navigator is interchangeable.
- The student mode does not show `has_person`, `has_object`, `unattended_minutes`.
- The administrator mode does not appear on a processing button or a false processing state.
- The seating map does not display original camera images.
- The seat map does not show the original polygon coordinates.
- No real personal information, school number, name, school card number.
- `forecast_30m` Shows “projected data are not available for the time being” when missing and does not forge forecasts.

## 10. Common problems

### Page cannot be opened

Check first if Streamlit is running:

```bash
curl -I http://localhost:8501
```

If not `200 OK`, restart the site.

### Changed style but the page did not change

Restart Streamlit and refresh the browser:

```bash
pgrep -fl "streamlit run src/dashboard/app.py|python3 -m streamlit"
kill <PID>
python3 -m streamlit run src/dashboard/app.py --server.port 8501 --server.headless true --browser.gatherUsageStats false
```

### The seat map doesn't show.

Inspection:

- Existence of `output/seat_status.json`;
- Seat data contains `seat_id`;
- Seat data contains valid `polygon`;
- Whether only the same `floor + zone + camera_id` is used for the same graph;
- `src/data/seats.json` Whether or not to fill the missing polygon.

### occupancy data not shown

Inspection:

- Existence of `output/crowd_status.json`;
- `capacity` greater than 0;
- `current_people` Validity;
- Whether `history` is empty.

### Test failed

Do not change the UI for the moment. Prioritize the failure to use the example name and check whether it is in violation:

- No changes to the `data_provider.py` data structure;
- Do not change `output/` and `src/data/`;
- Do not add random data;
- (a) Not to forge predictions;
- Do not add a new administrator processing status.

## 11. Don't do anything.

- Do not change `output/` or `src/data/` manually for the purpose of displaying effects.
- Do not add random numbers, random seating status or random predictions.
- Do not add a new administrator status field.
- Do not display original camera images or personal identity information.
- Do not move to Java, SpringBoot, Vue or React.
- Do not submit real video, surveillance frame, entry data records, keys, model weights to the warehouse.
