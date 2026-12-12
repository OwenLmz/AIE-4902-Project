# Library Seat System: Vision Pipeline

This module turns YOLO detections from images, video, or an RTSP stream into per-seat states. It maps detections to seat regions of interest (ROIs), applies occupancy rules, and writes results to Redis, MySQL, and local CSV for the API and dashboard.

## Setup

From the repository root on Windows (Python 3.10–3.12):

```powershell
cd vision
.\setup.ps1
```

The setup script creates `.image_algo_venv` at the repository root, installs dependencies, and downloads `models/yolov8n.pt`. If the model download fails, retry with the command below or put a copy of `yolov8n.pt` in `models/`.

```powershell
..\.image_algo_venv\Scripts\python.exe main.py --download-model-only
```

For a GPU server with CUDA-enabled PyTorch already installed, run `bash setup_server.sh` from this directory. The vision module does not ship with camera credentials, real campus imagery, or pretrained weights.

## Run without a database

Run the following commands from `vision/` after setup. Use your own authorized image or video. The program uses the fallback seat ROIs from `config.yaml`, skips MySQL and Redis, and writes local results under `outputs/`.

```powershell
# Single image or image folder. Put test images under images/ before using this example.
..\.image_algo_venv\Scripts\python.exe main.py --source images --camera-id CAM-3A --dry-run --skip-mysql --skip-redis --save-annotated

# Video: sample once per second and stop after 30 processed frames.
..\.image_algo_venv\Scripts\python.exe main.py --source demo.mp4 --camera-id CAM-3A --sample-interval-sec 1 --max-frames 30 --dry-run --skip-mysql --skip-redis --save-annotated
```

The `--image` option remains an alias for `--source`. When using multiple camera configurations, prefix input filenames with the camera ID, for example `CAM-3A_001.jpg`. If you do not have an image or model, use the [repository's simulated-data demo](../README.md#quick-start-with-mock-data) instead.

For a three-image smoke test using documented public samples:

```powershell
..\.image_algo_venv\Scripts\python.exe scripts\download_web_samples.py
..\.image_algo_venv\Scripts\python.exe main.py --config web_samples_config.yaml --dry-run --skip-mysql --skip-redis
```

The [sample sources](web_samples_sources.md) are provided for reference. The results in `outputs/web_samples/` are a sanity check, not an accuracy benchmark for a campus library. Filtered detections and annotations contain only the person and seat-object classes accepted by the configured thresholds; `latest_raw_detections.json` retains the full model output for debugging.

## Run with MySQL and Redis

1. Initialize MySQL with [the final schema](../library-seat-control-mvp/library_schema_fixed.sql).
2. Copy `.env.example` to `.env` and configure the database credentials. Do not commit the local `.env`.
3. Start Redis (the default address is `localhost:6379`).
4. Run from `vision/` with an image, video, or authorized RTSP source.

```powershell
..\.image_algo_venv\Scripts\python.exe main.py --source images --camera-id CAM-3A
```

The default RTSP interval is 30 seconds; use `--sample-interval-sec` to override it. If MySQL is unavailable, the code uses the four demo seats in `config.yaml` and still writes CSV. If Redis is unavailable, it logs a warning and continues, but cannot restore previous occupancy timing from Redis.

### Calibrate seat ROIs

Capture one representative frame from an authorized fixed camera, then mark one complete ROI per physical seat in seat-ID order.

```powershell
..\.image_algo_venv\Scripts\python.exe scripts\calibrate_rois.py --image camera_frame.jpg --camera-id CAM-3A --floor 3 --zone A --seat-ids F3-A01,F3-A02,F3-A03,F3-A04
```

The script produces a calibration preview and `outputs/seat_config_rois.sql`, which can be imported into MySQL. In connected mode the pipeline reads seat ROIs from `seat_config`.

## State rules and output

- A person in the ROI marks the seat as `occupied` and resets the suspicion timer.
- An object with no person starts or continues `object_only_since`. The default rule marks the seat as `suspected` after 20 minutes. Elapsed time is computed from timestamps, not processed-frame count.
- An empty seat starts as `free`. A previously occupied seat needs two consecutive empty frames before it is released.
- A disabled seat is `unavailable`.

The module batches writes to MySQL's `seat_status_log`, updates the Redis hash `seat:{seat_id}` with a 120-second TTL, and writes one latest row per seat to `outputs/latest_seat_status.csv`.

| Field | Meaning |
|---|---|
| `seat_id`, `floor`, `zone`, `camera_id` | Seat and camera identifiers |
| `roi_x1`, `roi_y1`, `roi_x2`, `roi_y2` | Complete seat ROI |
| `detected_at` | Detection timestamp |
| `has_person`, `has_object` | Person and object flags (0 or 1) |
| `status` | `free`, `occupied`, `suspected`, or `unavailable` |
| `suspect_duration` | Elapsed minutes with an object but no person |
| `image_name` | Image filename or video-frame timestamp |

Redis also stores `object_only_since` and maintains `suspect_min` and `updated_at` for older clients. See the [final data contract](../library-seat-control-mvp/docs/FINAL_DATA_CONTRACT.md) for the full interface.

## Training and evaluation

Use only material you have permission to use. Keep private data, downstream model weights, credentials, and generated results out of Git.

```bash
python scripts/prepare_dataset.py --archive training_data.zip
python scripts/auto_label.py --dataset datasets/seat_final --device 0
python scripts/validate_dataset.py --dataset datasets/seat_final
python scripts/train_model.py --data datasets/seat_final/data.yaml --image-size 640 --device 0
python scripts/evaluate_model.py --model runs/seat_final/yolov8n_640_stage2/weights/best.pt --device 0
```

Automatic labels are not human ground truth. Review and correct validation and test labels before using them to report formal accuracy. The final runtime configuration keeps the original YOLOv8n model at image size 960, with confidence thresholds of 0.40 for people and 0.25 for objects. The two fine-tuned candidates did not meet the five-percentage-point replacement criterion and introduced person false positives on the held-out backpack example. See the [training report](evaluation/FINAL_TRAINING_REPORT.md) and [dataset audit](evaluation/dataset_audit.md) for the selection criteria and limits.

## Tests

Run from `vision/`:

```bash
python -m unittest discover -s tests
```
