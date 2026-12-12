# Module Interface Design

This is an early design document. Its field names and examples may differ from the implementation. Use the [final data contract](../library-seat-control-mvp/docs/FINAL_DATA_CONTRACT.md) for integration.

# Vision Pipeline

## Overview

1. Run YOLO on images.
2. Write the results to **Redis** for live reads.
3. Also write the results to **MySQL `seat_status_log`** for historical queries.

---

## Step 1: Load seat coordinates from `seat_config`

`roi_x1, roi_y1, roi_x2, roi_y2` define the top-left and bottom-right pixel coordinates of a seat rectangle.
The original design assigns people or objects to a seat when the detection box overlaps its rectangle above an IoU threshold of 0.3.

---

## Step 2: Determine each seat state after inference

```
If has_person is True:
    status = 'occupied'
    suspect_duration = 0          ← reset the duration when a person appears

If has_person is False and has_object is True:
    suspect_duration = previous duration + sample interval in minutes
    If suspect_duration < 10:
        status = 'occupied'       ← brief absence; continue to treat as normal use
    If 10 <= suspect_duration < 20:
        status = 'occupied'       ← possible issue; do not flag yet
    If 20 <= suspect_duration < 30:
        status = 'suspected'      ← suspected seat holding; show yellow in the UI
    If suspect_duration >= 30:
        status = 'suspected'      ← highlight for administrator review

If has_person is False and has_object is False:
    status = 'free'
    suspect_duration = 0
```

> **Note:** Persist `suspect_duration` rather than resetting it on each inference pass.
> The original design reads the previous `suspect_min` from Redis before each pass and increments it.

---

## Step 3: Cache results in Redis for the UI

**Write one Redis hash per seat, using the key `seat:{seat_id}`.**

```python
import redis

r = redis.Redis(host='localhost', port=6379, decode_responses=True)

# Example write: seat F3-A01 has been suspected of being held for 22 minutes
r.hset('seat:F3-A01', mapping={
    'status':         'suspected',   # Required: one of the four values listed below
    'has_person':     '0',           # Required: string '0' or '1'
    'has_object':     '1',           # Required: string '0' or '1'
    'suspect_min':    '22',          # Required: integer as a string
    'floor':          '3',           # Required for UI filtering by floor
    'zone':           'A',           # Required
    'updated_at':     '2025-06-17 20:30:00'  # Required to show the last update in the UI
})
r.expire('seat:F3-A01', 120)  # Expire after 120 seconds so a disconnected camera does not leave stale data
```

**The status field accepts only these four values:**

| Status | Meaning |
|---|---|
| `free` | Free |
| `occupied` | In use, including brief absences |
| `suspected` | Suspected seat holding (object without a person for at least 20 minutes) |
| `unavailable` | Unavailable (closed or under maintenance, usually set manually) |

---

## Step 4: Write results to MySQL

```python
import pymysql
from datetime import datetime

def write_to_mysql(results: list):
    """
    results: list of results from one inference pass
    Each result has this shape:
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
    conn = pymysql.connect(host='localhost', user='root', password='your_password', db='smart_campus')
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

    cursor.executemany(sql, rows)   # Insert all seat rows in one batch
    conn.commit()
    cursor.close()
    conn.close()
```

> The original design proposed moving database writes off the inference path to avoid blocking inference.


---

# Frontend

## Overview

1. Read live data through the **API**, not directly from MySQL.
2. Load the initial snapshot with the REST API.
3. Receive seat updates over **WebSocket** after the initial load.
4. Send administrator actions and appeal decisions with POST requests.

---

## Endpoint summary

| Endpoint | Method | Purpose | Used by |
|---|---|---|---|
| `/api/floor/{floor_id}/seats` | GET | Read the seat states for one floor | Student and administrator views |
| `/api/crowding` | GET | Read crowding and forecast | Student home page |
| `/api/suspects` | GET | List seats suspected of being held | Administrator view |
| `/api/admin/action` | POST | Handle a suspected seat-holding case | Administrator view |
| `/api/appeal` | POST | Submit an appeal | Student view |
| `/api/appeal/{id}/handle` | POST | Resolve an appeal | Administrator view |
| `ws://host/ws/seats` | WebSocket | Stream seat updates | All pages |

---

## 1. Get seat states for one floor

**Purpose:** Load the initial data when a student opens the floor 3 view.

```
GET /api/floor/3/seats
```

**Example response:**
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

**Proposed status colors and labels:**

| Status | Color | Label |
|---|---|---|
| `free` | Green | Free |
| `occupied` | Red | In use |
| `suspected` | Orange/Yellow | Suspected seat holding |
| `unavailable` | Gray | Unavailable |

---

## 2. Read library crowding

**Purpose:** Show current crowding and forecast on the student home page.

```
GET /api/crowding
```

**Example response:**
```json
{
  "current_num": 832,
  "capacity": 2000,
  "level": "high",
  "level_label": "Crowded",
  "next_30min_num": 780,
  "next_30min_level": "medium",
  "next_30min_label": "Moderately crowded",
  "updated_at": "2025-06-17 20:30:00"
}
```

**Proposed crowding display rules:**

| Crowding level | Display label | Suggested color | Threshold (attendance/capacity) |
|---|---|---|---|
| `low` | Free | Green | < 50% |
| `medium` | Moderately crowded | Yellow | 50% ~ 75% |
| `high` | Crowded | Orange | 75% ~ 90% |
| `full` | Capacity warning | Red | > 90% |

---

## 3. List suspected cases for administrator review

**Purpose:** Show unresolved cases, sorted by longest duration first.

```
GET /api/suspects
```

**Example response:**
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

**Proposed priority labels:**

| Priority | Meaning | Suggested display |
|---|---|---|
| `urgent` | suspect_min ≥ 30; prioritize for review | Red label: Urgent |
| `normal` | suspect_min is in the 20–30 minute range | Orange label: Pending |

---

## 4. Submit an administrator action

**Purpose:** Apply the administrator decision after review.

```
POST /api/admin/action
```

**Request body:**
```json
{
  "seat_id": "F3-A01",
  "action": "release",
  "admin_id": 3,
  "note": "Confirmed at the seat; asked the student to remove the items."
}
```

**The action field accepts these four values:**

| Action | Meaning |
|---|---|
| `release` | Confirm seat holding and release the seat |
| `keep` | Confirm normal use and keep the current state |
| `hold` | Defer |
| `false_alarm` | Correct a false alarm |

**Example success response:**
```json
{
  "success": true,
  "message": "Action recorded",
  "seat_id": "F3-A01",
  "new_status": "free"
}
```

---

## 5. Submit a student appeal

**Purpose:** Submit a case when a student selects Appeal.

```
POST /api/appeal
```

**Request body:**
```json
{
  "seat_id": "F3-A01",
  "submitted_by": 1,
  "issue_type": "false_alarm",
  "description": "This is my seat. I stepped away to print a document and left my bag there."
}
```

**The issue_type field accepts these three values:**

| Issue type | Meaning |
|---|---|
| `false_alarm` | Request correction of a false alarm |
| `real_squatter` | Report seat holding |
| `other` | Other |

**Example response:**
```json
{
  "success": true,
  "appeal_id": 42,
  "message": "Appeal submitted; an administrator will review it within 30 minutes."
}
```

---

## 6. Resolve an appeal

```
POST /api/appeal/42/handle
```

**Request body:**
```json
{
  "handled_by": 3,
  "result": "false_alarm",
  "note": "Confirmed a false alarm and restored the seat state."
}
```

**The result field accepts these four values:**

| Result | Meaning | Display label |
|---|---|---|
| `confirmed` | Seat holding confirmed; seat released | "Seat holding confirmed; seat released" |
| `normal_use` | Normal use | "Normal use confirmed" |
| `false_alarm` | False alarm corrected | "False alarm; seat state restored" |
| `no_action` | Defer | "Defer" |

---

## WebSocket updates

**Purpose:** Receive seat-state updates without polling. The early design proposed publishing every 30 seconds.

**Connection URL:**
```
ws://localhost:8000/ws/seats
```

**Example server message after connection (changed seats only):**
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

**Original Vue 3 integration example:**
```javascript
// Connect when the component mounts
const ws = new WebSocket('ws://localhost:8000/ws/seats')

ws.onmessage = (event) => {
  const msg = JSON.parse(event.data)
  if (msg.type === 'seat_update') {
    msg.data.forEach(seat => {
      // Use seat_id to update only the matching seat on the page
      updateSeatStatus(seat.seat_id, seat.status, seat.suspect_min)
    })
  }
}

ws.onclose = () => {
  // Reconnect after three seconds
  setTimeout(() => connectWebSocket(), 3000)
}
```

> Update only nodes whose seat states changed.
