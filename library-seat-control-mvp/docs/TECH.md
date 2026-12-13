# Technical notes for the original seat control prototype

This midterm design describes the original mock pipeline. See the [application guide](../README.md) for the current demo, the [vision guide](../../vision/README.md) for the camera pipeline, and the [final data contract](FINAL_DATA_CONTRACT.md) for storage formats.

## Run the mock pipeline

Run the following commands from `library-seat-control-mvp/` in a Python 3.12 virtual environment.

```bash
python -m pip install -r requirements-api.txt
python -m src.main --mock
```

The prototype generates example detections, maps them to seats, updates seat states, and computes the current crowd level. To simulate a 20-minute interval, run `python -m src.main --mock --interval-minutes 20`. The prototype may carry forward the previous status from `output/seat_status.json`.

## Inspect individual steps

### 1. Detect people and belongings

```bash
python -m src.detection.yolo_detector --mock --output output/detections.json
```

With Ultralytics and OpenCV installed, the original detector also accepts a local image and model.

```bash
python -m src.detection.yolo_detector --image path/to/library.jpg --model yolov8n.pt --output output/detections.json
```

Sample detections

```json
{
  "source": "mock",
  "detections": [
    {"label": "laptop", "category": "object", "bbox": [78, 118, 154, 166]},
    {"label": "person", "category": "person", "bbox": [268, 68, 392, 232]}
  ]
}
```

### 2. Map detections to seats

A detection matches a seat if the bounding box center lies inside the seat polygon or the box overlaps the seat region sufficiently.

```bash
python -m src.seat_mapping.mapper --seats src/data/seats.json --detections output/detections.json --output output/mapped_seats.json
```

### 3. Update seat states

```bash
python -m src.state_machine.rules --mapped output/mapped_seats.json --previous output/seat_status.json --interval-minutes 5 --output output/seat_status.json
```

The original prototype accumulates minutes between observations. The final [vision module](../../vision/src/state.py) uses timestamps.

| Observation | Mock state | Corresponding storage value |
| --- | --- | --- |
| No person or belongings | `FREE` | `free` |
| Person present, timer reset | `OCCUPIED` | `occupied` |
| Belongings only, under 20 minutes | `POSSIBLY_OCCUPIED` | `occupied` |
| Belongings only, at least 20 minutes | `SUSPICIOUS` | `suspected` |

### 4. Calculate occupancy

```bash
python -m src.utils.crowding --gate-flow src/data/gate_flow.csv --capacity 220 --output output/crowd_status.json
```

The crowd level is `low` below 40% capacity, `medium` from 40% to just under 75%, and `high` at 75% or above.

### 5. View the dashboard

```bash
python -m streamlit run streamlit_app.py
```

The dashboard reads `output/seat_status.json` and `output/crowd_status.json`. Enabling automatic refresh reloads the data every five seconds.
