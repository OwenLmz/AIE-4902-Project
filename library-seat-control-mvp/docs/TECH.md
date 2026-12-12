# Smart CampusLibrary Seat Management System MVP Technical Note

> Historical technical design for the original mock pipeline. See the [final data contract](FINAL_DATA_CONTRACT.md) for current integration fields.

## Install

```bash
pip install -r requirements.txt
```

If YOLO is not installed for the time being or there is no real picture, you can run through with the mock data.

## Step 1: Target testing

Mock runs:

```bash
python3 -m src.detection.yolo_detector --mock --output output/detections.json
```

Real YOLOV8 runs:

```bash
python3 -m src.detection.yolo_detector --image path/to/library.jpg --model yolov8n.pt --output output/detections.json
```

Example of output:

```json
{
  "source": "mock",
  "detections": [
    {"label": "laptop", "category": "object", "bbox": [78, 118, 154, 166]},
    {"label": "person", "category": "person", "bbox": [268, 68, 392, 232]}
  ]
}
```

## Step 2: seat map

```bash
python3 -m src.seat_mapping.mapper \
  --seats src/data/seats.json \
  --detections output/detections.json \
  --output output/mapped_seats.json
```

Rule: The test box centre point falls into the seat polygon, or the test box overlaps sufficiently with the seat ROI, i.e. the test is considered to belong to the seat.

## Step 3: Status machine

```bash
python3 -m src.state_machine.rules \
  --mapped output/mapped_seats.json \
  --previous output/seat_status.json \
  --interval-minutes 5 \
  --output output/seat_status.json
```

Status rules:

- People: `OCCUPIED`, unattended belongings cumulatively zero.
- Unattended belongings and cumulatively less than 20 minutes: `POSSIBLY_OCCUPIED`.
- Unattended belongings and cumulatively greater than or equal to 20 minutes: `SUSPICIOUS`.
- No person or belongings: `FREE`.

## Step 4:Dashboard

```bash
streamlit run src/dashboard/app.py
```

Dashboard reads:

- `output/seat_status.json`
- `output/crowd_status.json`

Page default of 5 seconds to refresh.

## Step 5: ccupancy statistics

```bash
python3 -m src.utils.crowding \
  --gate-flow src/data/gate_flow.csv \
  --capacity 220 \
  --output output/crowd_status.json
```

Congested level:

- Usage < 40%: `low`
- Usage rate < 75%: `medium`
- Remaining: `high`

## One-inch full link.

```bash
python3 -m src.main --mock
```

To demonstrate the 20 minute rule, you can run:

```bash
python3 -m src.main --mock --interval-minutes 20
```

## Field differences from existing integration notess

The current MVP uses the uppercase state of the requirement. To connect the existing Redis/ MySQL documents, the following mapping can be made:

- `FREE` -> `free`
- `OCCUPIED` -> `occupied`
- `POSSIBLY_OCCUPIED` -> `occupied`
- `SUSPICIOUS` -> `suspected`

