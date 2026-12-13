# Smart Campus Library Seat Control System

AIE4902 team capstone · June–July 2026

A backpack on a library chair may belong to someone who has just stepped away. Our prototype starts a timer when it detects belongings at a seat without a person present. After 20 minutes it flags the seat for staff review. Students can check seat availability on a map.

## My contributions

I’m Mingze Li ([@OwenLmz](https://github.com/OwenLmz)). I developed the [computer vision module](vision/README.md).

- **Image recognition and seat mapping.** I built a YOLOv8n pipeline for images, video files, and RTSP streams. I mapped detections of people and belongings to each seat’s region of interest (ROI).
- **Seat status.** I used timestamps to keep the 20-minute rule consistent across different sampling rates. I implemented the CSV, Redis, and MySQL output adapters and JSON exports for detections.
- **Model evaluation.** I compared two models fine-tuned on a GPU with the original YOLOv8n. On a test set labeled by YOLOv8x, the original model achieved a macro F1 of 0.537 compared with 0.517 for the 960-pixel fine-tuned model. I kept the original model and set separate confidence thresholds for people and objects. The [training report](vision/evaluation/FINAL_TRAINING_REPORT.md) explains how the labels were generated and what the comparison can establish.
- **Testing.** I completed [15 automated tests](vision/tests/test_core.py) covering detection filtering, ROI matching, state transitions, timing, and output compatibility.

Yuhang Zhou developed the Streamlit dashboard. Yujie Zhu worked on the database schema, simulated data, and import workflow. See the [team contribution record](library-seat-control-mvp/docs/contribution_table_template.md) for code and commit links.

## Quick start with mock data

From the repository root, run these commands with Python 3.12 in a virtual environment. The demo uses simulated detections and library data. It runs without a camera, GPU, model weights, MySQL, or Redis.

```bash
cd library-seat-control-mvp
python -m pip install -r requirements-api.txt
python -m src.main --mock
python -m streamlit run streamlit_app.py
```

Open [localhost:8501](http://localhost:8501). The dashboard reads local JSON files from `output/` by default and supports English and Chinese. To test the detector on images, follow the [three-image example](vision/README.md#try-three-public-images).

## Code and tests

| Component | Where to start | Test command |
| --- | --- | --- |
| Computer vision | [Setup and examples](vision/README.md) · [Pipeline](vision/src/pipeline.py) · [Seat states](vision/src/state.py) | Run `python -m unittest discover -s tests` in `vision/` |
| API and dashboard | [Application guide](library-seat-control-mvp/README.md) · [Data contract](library-seat-control-mvp/docs/FINAL_DATA_CONTRACT.md) | Run `python -m unittest discover -s tests` in `library-seat-control-mvp/` |
| Data engineering | [Schemas, simulation, and imports](data-engineering/README.md) | See the [acceptance record](FINAL_ACCEPTANCE.md) |

## Scope

We tested the prototype with sample images, local video, and simulated data. The live campus camera and the team’s shared MySQL and Redis services were unavailable for end-to-end testing. Some evaluation labels came from a teacher model, so the reported scores are preliminary. Campus footage, credentials, and model weights are excluded from the source tree. The offline demo works without the separate training dataset.

[Project documentation and midterm archive](library-seat-control-mvp/docs/README.md)
