# Library seat dashboard operations handbook

Use the [application guide](../README.md) for a quick start. This handbook covers the offline demo, optional API connection, and troubleshooting. See the [vision guide](../../vision/README.md) for inference on images or video.

## Run the offline demo

From the repository root, use a Python 3.12 virtual environment. Run subsequent commands from `library-seat-control-mvp/`.

```bash
cd library-seat-control-mvp
python -m pip install -r requirements-api.txt
python -m src.main --mock
python -m streamlit run streamlit_app.py
```

Open [localhost:8501](http://localhost:8501). The default dashboard reads `output/seat_status.json` and `output/crowd_status.json`. If a local configuration selects the API or CSV adapter, set `DASHBOARD_DATA_SOURCE=json` before starting Streamlit.

The mock command updates the JSON files in `output/` and can carry over the duration of unattended occupancy from a previous run. If the sample files already exist, you can start Streamlit directly. Keep the test fixtures separate from demo outputs.

## Connect the optional API

Set up MySQL and Redis as described in the [application guide](../README.md#run-the-api). Start the service in a separate terminal using the same environment.

```bash
python run_api.py
```

Check the service and its data sources.

```bash
curl http://127.0.0.1:8000/health
curl http://127.0.0.1:8000/api/floor/3/seats
curl http://127.0.0.1:8000/api/crowding
```

A successful HTTP request to `/health` can still return a degraded status if MySQL or Redis is unavailable. Inspect the response body for details.

Before restarting the dashboard, choose the appropriate commands for your shell.

**PowerShell**

```powershell
$env:DASHBOARD_DATA_SOURCE = "api"
$env:DASHBOARD_API_BASE_URL = "http://127.0.0.1:8000"
```

**Bash**

```bash
export DASHBOARD_DATA_SOURCE=api
export DASHBOARD_API_BASE_URL=http://127.0.0.1:8000
```

Start Streamlit again in the terminal where you set the variables.

```bash
python -m streamlit run streamlit_app.py --server.port 8501 --server.headless true --browser.gatherUsageStats false
```

## Check the interface

- Use the language control to select English or Chinese. The application defaults to English.
- In student mode, check Overview, Area Advice, Seat Map, and Crowd Trend. Students should see seat availability without detection details such as `has_person`, `has_object`, or `unattended_minutes`.
- Enable Admin to inspect Admin Overview, Anomalies, and Locate. These views let staff review and locate flagged seats. The dashboard does not record enforcement actions.
- Check the data source and update time. If you enable automatic refresh, the dashboard reloads every five seconds.
- Verify that the demo identifies simulated data, keeps camera images and personal information out of the interface, and displays unavailable forecasts as missing.

## Run checks after changes

Run the application tests and check that the dashboard modules compile.

```bash
python -m unittest discover -s tests
python -m py_compile src/dashboard/app.py src/dashboard/data_provider.py src/dashboard/components.py src/dashboard/styles.py src/dashboard/seat_layout.py
```

With Streamlit running, `curl -I http://localhost:8501` should return HTTP 200. Check the rendered page separately for data or layout problems.

### Troubleshooting

| Symptom | What to check |
| --- | --- |
| Page unavailable or stale styles | Stop your Streamlit process with Ctrl+C in its terminal, restart it, and refresh the page. Check the port in the terminal output. |
| Missing seat map | Check the seat IDs, polygon coordinates, and fallback geometry in `src/data/seats.json`. Keep each floor, zone, and camera combination on its own map. |
| Missing crowd data | Check `output/crowd_status.json`, the current count, positive capacity, and whether any history is available. |
| Unexpected seat status | Check the selected data source and previous seat state before rerunning the mock command. See the [final data contract](FINAL_DATA_CONTRACT.md). |
| Failing test | Reproduce the failure with the corresponding file in `tests/fixtures/` or a temporary directory. Check the provider schema and data validation before changing the UI. |

## Demo data and privacy

Use the supplied synthetic inputs. Do not edit output values to simulate a result or invent missing occupancy counts, forecasts, or handling decisions. Keep surveillance footage, real entry logs, identifying records, credentials, and model weights out of Git. Review the [repository checklist](git_safety_checklist.md) before committing.
