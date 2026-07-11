# Final Acceptance Record

Date: 2026-07-11

## Completed checks

| Area | Result |
|---|---|
| Dataset preparation | 105 images, split into 66 train / 16 validation / 23 test without exact file leakage |
| GPU training | YOLOv8n 640 and 960 two-stage candidates completed on RTX 4090 D |
| Final model decision | Original YOLOv8n retained; custom model did not satisfy the replacement rule |
| School image | `has_person=0`, `has_object=1`, `occupied`, business detections only `backpack` and `bottle` |
| Local CPU | Functional result passed at 960; inference about 3.0-3.3 seconds versus 30-second sampling interval |
| Video input | Three sampled MP4 frames completed with CSV, JSON and annotated images |
| Image-algorithm tests | 15/15 passed on the server and locally |
| API/Dashboard tests | 85/85 passed in an isolated full-dependency environment |
| FastAPI process | `/health` returned HTTP 200 with an expected `degraded` status when MySQL/Redis were absent |
| Streamlit process | Home page returned HTTP 200 |
| CUDA environment | PyTorch 2.4 NVIDIA build, CUDA available, CUDA tensor operation passed |
| Security scan | No dataset archive, model weight, `.env`, SSH key, server address or real school image tracked by Git |

## External integration boundaries

- A real school RTSP URL was not available, so RTSP reconnect behavior is implemented but cannot be live-tested against the school camera before access is issued.
- The server did not have the team's MySQL and Redis credentials/services. Failure handling, field compatibility, TTL, publishing and SQL behavior are covered by tests; a live write/read check should be performed when the shared services are started.
- Validation/test labels are teacher pseudo labels rather than fully corrected manual ground truth. Numerical detection metrics are engineering evidence, not a claim of production accuracy.

These external dependencies do not block the course deliverable. The repository contains reproducible code, fixed interfaces, tests, setup files and honest limitations; private data and secrets remain outside Git.
