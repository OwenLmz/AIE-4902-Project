# Smart Campus Library Seat System

AIE4902 team course project. This prototype maps people and objects detected in images or video to individual library seats. A timestamp-based state machine distinguishes free and occupied seats from seats that may have been held with an unattended object. The live integration is designed to publish status through Redis and MySQL for a FastAPI service and a Streamlit dashboard.

```text
Images or video -> YOLO detections -> seat regions -> seat-state rules
                -> CSV / Redis / MySQL -> API and dashboard
```

## My contributions

My work (Mingze Li, [@OwenLmz](https://github.com/OwenLmz)) focused on the [vision module](vision/README.md). I added the YOLOv8n baseline, seat-region mapping, state rules, and CSV, Redis, and MySQL output adapters. I also added vision tests and documented the model-selection experiments. The repository includes the rest of the team’s work, including the database, simulated data, and dashboard, to show how the modules fit together.

## Quick start with mock data

Use Python 3.12. The demo uses built-in detections and simulated library data. It does not need a GPU, model weights, live camera, MySQL, or Redis.

```bash
cd library-seat-control-mvp
python -m pip install -r requirements-api.txt
python -m src.main --mock
python -m streamlit run streamlit_app.py
```

The pipeline writes the simulated outputs to `output/`. The dashboard defaults to the local JSON outputs unless a different data source is configured. Use its language control to switch between English and Chinese.

To run the application tests, use `python -m unittest discover -s tests` from `library-seat-control-mvp/`. The [vision guide](vision/README.md) covers its separate setup and tests.

## Repository map

- [Vision](vision/README.md): image, video, and RTSP input; YOLO inference; seat mapping and state transitions; training and evaluation scripts.
- [API and dashboard](library-seat-control-mvp/README.md): FastAPI, Redis/WebSocket updates, and Streamlit views.
- [Data engineering](data-engineering/README.md): SQL schemas, simulation scripts, and sample data.
- [Interface contract](library-seat-control-mvp/docs/FINAL_DATA_CONTRACT.md) and [final acceptance record](FINAL_ACCEPTANCE.md).

## Scope and limitations

This is a course prototype, not a production deployment. The offline demo uses mock data. The live campus RTSP feed and the team's shared MySQL/Redis services were not tested end to end. Some model evaluation labels are machine-generated; reported metrics are engineering checks, not independently annotated accuracy estimates. Real campus footage, credentials, and model weights are not part of the source checkout. The optional training data release is not needed for the offline demo.
