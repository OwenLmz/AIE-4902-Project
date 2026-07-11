# AIE-4902 Smart Campus Library Seat System

Final course project pipeline:

```text
Image / video / RTSP
-> YOLO business detections
-> one ROI per physical seat
-> time-based seat state machine
-> Redis + MySQL + CSV
-> FastAPI + WebSocket
-> Streamlit Dashboard
```

## Modules

- [`图像算法`](图像算法/README.md): image, video and RTSP inference; ROI mapping; seat state machine; storage writers; dataset and GPU training tools.
- [`library-seat-control-mvp`](library-seat-control-mvp/README.md): MySQL schema, FastAPI service, Redis WebSocket bridge and Streamlit dashboard.
- [`数据建设`](数据建设): simulation scripts and generated data interface from the data-structure module.

The authoritative final field contract is [`library-seat-control-mvp/docs/FINAL_DATA_CONTRACT.md`](library-seat-control-mvp/docs/FINAL_DATA_CONTRACT.md).

Raw training data, real monitoring images/videos, `.env`, SSH keys, generated outputs, virtual environments and model weights are intentionally excluded from Git. Each module includes configuration examples and reproducible setup instructions.
