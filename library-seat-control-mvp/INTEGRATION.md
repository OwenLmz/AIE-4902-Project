# Smart Campus: Historical Integration Design

> Historical interface design. Examples preserve earlier field names and proposed behavior. For the current interface, use the [final data contract](docs/FINAL_DATA_CONTRACT.md).

## Vision pipeline

## Summary

1. Run YOLO on the image.
2. Write results to **Redis** for real-time reads.
3. Write results to the MySQL `seat_status_log` table for historical queries.

---

### Step 1: Read seat coordinates from `seat_config`

`roi_x1, roi_y1, roi_x2, roi_y2` define the seat rectangle in the image, using the top-left and bottom-right coordinates in pixels.
The original design assigns a person or object to a seat when its detection box overlaps the seat rectangle at IoU > 0.3.

---

### Step 2: Determine each seat’s state after inference

```
If has_person is true:
    status = 'occupied'
    suspect_duration = 0          ← A person is present; reset the duration

If has_person is false and has_object is true:
    suspect_duration = previous duration + sampling interval (minutes)
    If suspect_duration < 10:
        status = 'occupied'       ← The occupant left briefly; treat this as normal use
    If 10 <= suspect_duration < 20:
        status = 'occupied'       ← Minor anomaly; do not flag yet
    If 20 <= suspect_duration < 30:
        status = 'suspected'      ← Suspected seat holding; display a yellow indicator
    If suspect_duration >= 30:
        status = 'suspected'      ← Prioritize for admin review; the dashboard highlights the seat

If both has_person and has_object are false:
    status = 'free'
    suspect_duration = 0
```

> Persist `suspect_duration` rather than starting it from zero after each inference run.
> The initial proposal was to read the previous `suspect_min` from Redis and accumulate time. The final code uses elapsed time from stored timestamps.

---

### Step 3: Write current states to Redis

Write one Redis hash per seat with the key `seat:{seat_id}`.

```python
import redis

r = redis.Redis(host='localhost', port=6379, decode_responses=True)

# Example: suspected seat holding at F3-A01 for 22 minutes
r.hset('seat:F3-A01', mapping={
    'status':         'suspected',   # Required; use one of the four values below
    'has_person':     '0',           # Required; a string containing '0' or '1'
    'has_object':     '1',           # Required; a string containing '0' or '1'
    'suspect_min':    '22',          # Required; serialize the integer as a string
    'floor':          '3',           # Required; lets the dashboard filter by floor
    'zone':           'A',           # Required
    'updated_at':     '2025-06-17 20:30:00'  # Required; displayed as the last update time
})
r.expire('seat:F3-A01', 120)  # Use a 120-second TTL so stale values expire if the camera disconnects
```

The `status` field accepts four values:

| status | Meaning |
|---|---|
| `free` | Free |
| `occupied` | In use (with people + short absences) |
| `suspected` | Belongings left at an unoccupied seat for at least 20 minutes |
| `unavailable` | Not available (maintenance/closure, usually manually set) |

---

### Step 4: Write results to MySQL

```python
import pymysql
from datetime import datetime

def write_to_mysql(results: list):
    """
    results: List of results after one inference run
    Each element has the following format:
    {
        'seat_id': 'F3-A01',
        'floor': 3,
        'zone': 'A',
        'has_person': False,
        'has_object': True,
        'status': 'suspected',
        'suspect_duration': 22
    }
    """
    conn = pymysql.connect(host='localhost', user='root', password='your-local-password', db='smart_campus')
    cursor = conn.cursor()

    sql = """
        INSERT INTO seat_status_log
            (seat_id, floor, zone, detected_at, has_person, has_object, status, suspect_duration)
        VALUES
            (%s, %s, %s, %s, %s, %s, %s, %s)
    """
    rows = [
        (
            r['seat_id'],
            r['floor'],
            r['zone'],
            datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            1 if r['has_person'] else 0,
            1 if r['has_object'] else 0,
            r['status'],
            r['suspect_duration']
        )
        for r in results
    ]

    cursor.executemany(sql, rows)   # Batch insert results for all seats
    conn.commit()
    cursor.close()
    conn.close()
```

> The original design suggested asynchronous writes to avoid blocking inference. The synchronous example above would need to run in a worker to avoid blocking an event loop.


---

## Dashboard integration

## Summary

1. Read real-time data from the API rather than querying MySQL directly.
2. Use the REST API to load a full initial snapshot.
3. Then listen for changed seat states over the WebSocket.
4. Send admin actions and appeal decisions to the relevant POST endpoints.

---

### Endpoint overview

| Endpoint | Method | Purpose | Audience |
|---|---|---|---|
| `/api/floor/{floor_id}/seats` | GET | Retrieving all seats of a certain floor | Students, Administrators |
| `/api/crowding` | GET | Get current library occupancy and forecast | Student Home Page |
| `/api/suspects` | GET | List suspected seat-holding events | Administrator view |
| `/api/admin/action` | POST | Record an administrator action | Administrator view |
| `/api/appeal` | POST | Submit a student appeal | Student view |
| `/api/appeal/{id}/handle` | POST | Handle a student appeal | Administrator view |
| `ws://host/ws/seats` | WebSocket | Real-time seating change | All pages |

---

### 1. Get all seat states for a floor

Load the floor snapshot when a student first opens that floor.

```
GET /api/floor/3/seats
```

Example response:
```json
[
  {
    "seat_id": "F3-A01",
    "floor": 3,
    "zone": "A",
    "status": "suspected",
    "has_person": false,
    "has_object": true,
    "suspect_min": 22,
    "updated_at": "2025-06-17 20:30:00"
  },
  {
    "seat_id": "F3-A02",
    "floor": 3,
    "zone": "A",
    "status": "occupied",
    "has_person": true,
    "has_object": true,
    "suspect_min": 0,
    "updated_at": "2025-06-17 20:30:00"
  },
  {
    "seat_id": "F3-A03",
    "floor": 3,
    "zone": "A",
    "status": "free",
    "has_person": false,
    "has_object": false,
    "suspect_min": 0,
    "updated_at": "2025-06-17 20:30:00"
  }
]
```

Proposed UI labels:

| status | Show Colours | Show text |
|---|---|---|
| `free` | Green | Free |
| `occupied` | Red | In use |
| `suspected` | Orange/Yellow | Suspected seat holding |
| `unavailable` | Grey | Not Available |

---

### 2. Get library occupancy and forecast

Used for the occupancy card and forecast on the student homepage.

```
GET /api/crowding
```

Example response:
```json
{
  "current_num": 832,
  "capacity": 2000,
  "level": "high",
  "level_label": "High occupancy",
  "next_30min_num": 780,
  "next_30min_level": "medium",
  "next_30min_label": "Moderate occupancy",
  "updated_at": "2025-06-17 20:30:00"
}
```

Display rules for **level:**

| Value | Display label | Color | Threshold (occupancy / capacity) |
|---|---|---|---|
| `low` | Free | Green | < 50% |
| `medium` | Moderate overcrowding | Yellow | 50% ~ 75% |
| `high` | Overcrowding | Orange | 75% ~ 90% |
| `full` | Full alert. | Red | > 90% |

---

### 3. List suspected seat holding

For the administrator queue, sorted by duration, longest first.

```
GET /api/suspects
```

Example response:
```json
[
  {
    "seat_id": "F3-A01",
    "floor": 3,
    "zone": "A",
    "status": "suspected",
    "suspect_min": 35,
    "priority": "urgent",
    "updated_at": "2025-06-17 20:30:00"
  },
  {
    "seat_id": "F2-B07",
    "floor": 2,
    "zone": "B",
    "status": "suspected",
    "suspect_min": 21,
    "priority": "normal",
    "updated_at": "2025-06-17 20:28:00"
  }
]
```

Priority rules:

| value | Meaning | Suggested presentation |
|---|---|---|
| `urgent` | `suspect_min` ≥ 30; review first | Red label, "Emergency." |
| `normal` | 20 ≤ `suspect_min` < 30 | Orange label, "Pending review" |

---

### 4. Record an administrator action

The proposed interface called this endpoint when an administrator confirmed seat holding or normal use.

```
POST /api/admin/action
```

Request:
```json
{
  "seat_id": "F3-A01",
  "action": "release",
  "admin_id": 3,
  "note": "Verified in person; the student was asked to remove the belongings"
}
```

Allowed `action` values:

| Action Value | Meaning |
|---|---|
| `release` | Confirming seat holding and releasing seating |
| `keep` | Normal use, seating status maintained |
| `hold` | Not yet. |
| `false_alarm` | System miscalculation. Correct the state. |

Example success response:
```json
{
  "success": true,
  "message": "Action recorded",
  "seat_id": "F3-A01",
  "new_status": "free"
}
```

---

### 5. Submit a student appeal

The proposed student appeal form called this endpoint.

```
POST /api/appeal
```

Request:
```json
{
  "seat_id": "F3-A01",
  "submitted_by": 1,
  "issue_type": "false_alarm",
  "description": "This is my seat. I left briefly to print a document and my bag is still there."
}
```

Allowed `issue_type` values:

| issue_type value | Meaning |
|---|---|
| `false_alarm` | Consider the system miscalculated and apply for correction. |
| `real_squatter` | Reporting the real Seat Holding. |
| `other` | Other issues |

Example response:
```json
{
  "success": true,
  "appeal_id": 42,
  "message": "Appeal submitted; an administrator will review it within 30 minutes"
}
```

---

### 6. Handle a student appeal

```
POST /api/appeal/42/handle
```

Request:
```json
{
  "handled_by": 3,
  "result": "false_alarm",
  "note": "Confirmed in person as a false alarm; the seat state was restored"
}
```

Allowed `result` values:

| Result | Meaning | Proposed label |
|---|---|---|
| `confirmed` | Confirm that Seat Holding is released. | "seat holding and released." |
| `normal_use` | Normal use | "Recognised for normal use." |
| `false_alarm` | System miscalculation corrected. | "A miscalculation, restored state." |
| `no_action` | Not yet. | "Standing off." |

---

### WebSocket updates

The proposed client listens for changes instead of polling. The configured camera sampling interval was 30 seconds.

Connection address:
```
ws://localhost:8000/ws/seats
```

Example message, showing changed seats only:
```json
{
  "type": "seat_update",
  "data": [
    {
      "seat_id": "F3-A01",
      "floor": 3,
      "status": "suspected",
      "suspect_min": 23,
      "updated_at": "2025-06-17 20:30:30"
    },
    {
      "seat_id": "F3-A03",
      "floor": 3,
      "status": "occupied",
      "suspect_min": 0,
      "updated_at": "2025-06-17 20:30:30"
    }
  ]
}
```

Historical Vue 3 example (the final dashboard uses Streamlit):
```javascript
// Open the connection in the component onMounted hook
const ws = new WebSocket('ws://localhost:8000/ws/seats')

ws.onmessage = (event) => {
  const msg = JSON.parse(event.data)
  if (msg.type === 'seat_update') {
    msg.data.forEach(seat => {
      // Find the displayed seat by seat_id and update its status
      updateSeatStatus(seat.seat_id, seat.status, seat.suspect_min)
    })
  }
}

ws.onclose = () => {
  // Reconnect after three seconds
  setTimeout(() => connectWebSocket(), 3000)
}
```

> When possible, update only the affected seats.
