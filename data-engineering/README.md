# Data Engineering

This module defines the MySQL schema and simulates library gate traffic and seat occupancy. The sample records are synthetic; they are not production library data.

| Path | Purpose |
| --- | --- |
| [`schema/`](schema/) | Original and v2 MySQL schemas with sample records |
| [`data-generator/`](data-generator/) | Deterministic Python scripts and example CSV outputs |
| [`data-import/`](data-import/) | Ready-to-import SQL files for the corresponding schema |
| [`module-interface.md`](module-interface.md) | Historical interface design; see the [final data contract](../library-seat-control-mvp/docs/FINAL_DATA_CONTRACT.md) for integration |

The v2 schema adds `gate_log.capacity`. Use the v2 import with the v2 schema and the original import with the original schema.

## Generate synthetic data

Install NumPy and pandas, then run the v2 script from a scratch directory. It writes `gate_log_simulation.csv`, `seat_status_simulation.csv`, and `import_simulation.sql` to the current working directory.

```bash
python -m pip install numpy pandas
python /path/to/AIE-4902-Project/data-engineering/data-generator/generate_sim_data_v2.py
```

The generator does not require a MySQL connection. Before importing into a local development database, create its tables with [`schema/library_schema_v2.sql`](schema/library_schema_v2.sql).

## Vision training media

The training image and video archive is separate from the source tree. It is available as `training_data.zip` in the [training media release](https://github.com/OwenLmz/AIE-4902-Project/releases/tag/Training_dataset). It is not required for the simulated application demo.
