"""
Smart Campus simulation data generator
Outputs:
  1. gate_log_simulation.csv     30 days of simulated gate traffic at 30-minute intervals
  2. seat_status_simulation.csv  30 days of simulated data for four seats at 30-minute intervals
  3. import_simulation.sql       SQL statements for importing into MySQL

Usage:
  python generate_sim_data_v2.py

Dependencies:
  pip install pandas numpy
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import os

# ── Use fixed random seeds so output is reproducible ──────────────────────────
random.seed(42)
np.random.seed(42)

# ── Simulation parameters ─────────────────────────────────────────────────────
START_DATE      = datetime(2025, 4, 1)
END_DATE        = datetime(2025, 4, 30, 23, 30)
CAPACITY        = 2000          # Total library seat capacity
INTERVAL_MIN    = 30            # Sample interval in minutes
DEMO_SEATS      = ['F3-A01', 'F3-A02', 'F3-A03', 'F3-A04']  # Seats in the demo area

# Exam weeks increase target occupancy by 50 percent
EXAM_PERIODS = [
    (datetime(2025, 4, 21), datetime(2025, 4, 27)),
]

# ── Helper functions ─────────────────────────────────────────────────────
def is_exam_week(dt: datetime) -> int:
    for start, end in EXAM_PERIODS:
        if start.date() <= dt.date() <= end.date():
            return 1
    return 0


def library_open(dt: datetime) -> bool:
    """The library is open from 08:00 to 22:00."""
    return 8 <= dt.hour < 22


def target_occupancy(dt: datetime) -> float:
    """
    Return the target occupancy ratio (0 to 1) for the current time.
    Occupancy rises in the morning, steadies in the afternoon, and peaks at 19:00–21:00. Apply 1.5× for exam weeks and 0.65× on weekends.
    """
    if not library_open(dt):
        return 0.0

    # Hourly baseline ratios for weekdays
    base_by_hour = {
        8: 0.12, 9: 0.28, 10: 0.42, 11: 0.52,
        12: 0.38, 13: 0.44, 14: 0.55, 15: 0.60,
        16: 0.57, 17: 0.50, 18: 0.44, 19: 0.72,
        20: 0.85, 21: 0.78,
    }
    base = base_by_hour.get(dt.hour, 0.30)

    # Apply the exam-week increase
    if is_exam_week(dt):
        base = min(base * 1.5, 0.97)

    # Reduce weekend occupancy
    if dt.weekday() >= 5:   # 5 = Saturday, 6 = Sunday
        base *= 0.65

    # Add Gaussian noise to simulate natural variation
    noise = np.random.normal(0, 0.03)
    return float(np.clip(base + noise, 0.0, 1.0))


def crowding_level(ratio: float) -> str:
    if ratio < 0.50:  return 'low'
    if ratio < 0.75:  return 'medium'
    if ratio < 0.90:  return 'high'
    return 'full'


def seat_state_from_occupancy(occ_ratio: float) -> dict:
    """
    Generate a random seat state based on overall library occupancy.
    People and objects are more likely at higher occupancy.
    """
    r = random.random()
    person_prob  = occ_ratio * 0.75   # Probability of a person
    object_prob  = occ_ratio * 0.20   # Probability of an object without a person

    if r < person_prob:
        return {'has_person': 1, 'has_object': 1, 'status': 'occupied',  'suspect_duration': 0}
    if r < person_prob + object_prob:
        # Assign a random duration to an object-only detection
        duration = random.choice([5, 10, 15, 20, 25, 30, 35, 40])
        if duration >= 20:
            status = 'suspected'
        else:
            status = 'occupied'   # Under 20 minutes is treated as normal use
        return {'has_person': 0, 'has_object': 1, 'status': status, 'suspect_duration': duration}
    return {'has_person': 0, 'has_object': 0, 'status': 'free', 'suspect_duration': 0}


# ═══════════════════════════════════════════════════════════════
# 1. Generate gate_log (gate traffic)
# ═══════════════════════════════════════════════════════════════
print("Generating gate_log data...")

gate_rows = []
total_in = 0
cur = START_DATE

while cur <= END_DATE:
    occ = target_occupancy(cur)
    target_num = int(CAPACITY * occ)

    if library_open(cur):
        diff = target_num - total_in
        if diff > 0:
            enter = max(0, diff + random.randint(0, 25))
            exit_ = max(0, random.randint(0, 18))
        else:
            enter = max(0, random.randint(0, 18))
            exit_ = max(0, -diff + random.randint(0, 25))
    else:
        # When closed, allow exits only
        enter = 0
        exit_ = min(total_in, random.randint(5, 40)) if total_in > 0 else 0

    total_in = int(np.clip(total_in + enter - exit_, 0, CAPACITY))
    ratio    = total_in / CAPACITY

    gate_rows.append({
        'recorded_at':      cur.strftime('%Y-%m-%d %H:%M:%S'),
        'enter_count':      enter,
        'exit_count':       exit_,
        'total_in_library': total_in,
        'capacity':         CAPACITY,
        'crowding_level':   crowding_level(ratio),
        'is_exam_week':     is_exam_week(cur),
        'day_of_week':      cur.weekday() + 1,   # 1 = Monday, 7 = Sunday
        'hour_of_day':      cur.hour,
    })
    cur += timedelta(minutes=INTERVAL_MIN)

gate_df = pd.DataFrame(gate_rows)
gate_df.to_csv('gate_log_simulation.csv', index=False, encoding='utf-8-sig')
print(f"  ✓ gate_log_simulation.csv — {len(gate_df)} records")


# ═══════════════════════════════════════════════════════════════
# 2. Generate seat_status_log for four demo seats
# ═══════════════════════════════════════════════════════════════
print("Generating seat_status_log data...")

seat_rows = []
seat_meta = {
    'F3-A01': {'floor': 3, 'zone': 'A'},
    'F3-A02': {'floor': 3, 'zone': 'A'},
    'F3-A03': {'floor': 3, 'zone': 'A'},
    'F3-A04': {'floor': 3, 'zone': 'A'},
}

# Use the gate occupancy ratio at each timestamp to simulate seat states
gate_ratio = {
    row['recorded_at']: row['total_in_library'] / CAPACITY
    for _, row in gate_df.iterrows()
}

for ts, ratio in gate_ratio.items():
    for seat_id in DEMO_SEATS:
        meta  = seat_meta[seat_id]
        state = seat_state_from_occupancy(ratio)
        seat_rows.append({
            'seat_id':          seat_id,
            'floor':            meta['floor'],
            'zone':             meta['zone'],
            'detected_at':      ts,
            'has_person':       state['has_person'],
            'has_object':       state['has_object'],
            'status':           state['status'],
            'suspect_duration': state['suspect_duration'],
        })

seat_df = pd.DataFrame(seat_rows)
seat_df.to_csv('seat_status_simulation.csv', index=False, encoding='utf-8-sig')
print(f"  ✓ seat_status_simulation.csv — {len(seat_df)} records")


# ═══════════════════════════════════════════════════════════════
# 3. Generate SQL import statements
# ═══════════════════════════════════════════════════════════════
print("Generating import_simulation.sql...")

def df_to_insert(df: pd.DataFrame, table: str, chunk: int = 200) -> list[str]:
    """Split the DataFrame into batches of chunk rows for INSERT statements."""
    cols = ', '.join(df.columns)
    stmts = []
    for i in range(0, len(df), chunk):
        batch = df.iloc[i:i+chunk]
        vals  = []
        for _, row in batch.iterrows():
            row_vals = []
            for v in row:
                if pd.isna(v):
                    row_vals.append('NULL')
                elif isinstance(v, str):
                    v_esc = v.replace("'", "''")
                    row_vals.append(f"'{v_esc}'")
                else:
                    row_vals.append(str(int(v) if float(v) == int(v) else v))
            vals.append(f"({', '.join(row_vals)})")
        stmts.append(f"INSERT INTO {table} ({cols}) VALUES\n" + ',\n'.join(vals) + ';')
    return stmts

with open('import_simulation.sql', 'w', encoding='utf-8') as f:
    f.write("-- Smart Campus simulation data import\n")
    f.write("-- Create the tables with library_schema_v2.sql before importing\n")
    f.write("USE smart_campus;\n\n")

    f.write("-- ── gate_log ──────────────────────────────────────\n")
    for stmt in df_to_insert(gate_df, 'gate_log'):
        f.write(stmt + '\n\n')

    f.write("-- ── seat_status_log ───────────────────────────────\n")
    for stmt in df_to_insert(seat_df, 'seat_status_log'):
        f.write(stmt + '\n\n')

print(f"  ✓ import_simulation.sql written")

# ═══════════════════════════════════════════════════════════════
# 4. Data quality checks
# ═══════════════════════════════════════════════════════════════
print("\n── Data quality checks ──")
print(f"gate_log  total records: {len(gate_df)}")
print(f"  Crowding levels:\n{gate_df['crowding_level'].value_counts().to_string()}")
print(f"  Records during exam weeks: {gate_df['is_exam_week'].sum()}")
print(f"  Library occupancy range: {gate_df['total_in_library'].min()} ~ {gate_df['total_in_library'].max()}")
print(f"  Peak occupancy during exam weeks: {gate_df[gate_df['is_exam_week']==1]['total_in_library'].max()}")
print(f"  Peak occupancy outside exam weeks: {gate_df[gate_df['is_exam_week']==0]['total_in_library'].max()}")

print(f"\nseat_status_log total records: {len(seat_df)}")
print(f"  Seat state distribution:\n{seat_df['status'].value_counts().to_string()}")
print(f"  Records suspected of seat holding: {(seat_df['status']=='suspected').sum()}")
print("\n── Generation complete ──")
