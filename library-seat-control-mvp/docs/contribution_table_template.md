# Team contributions

This record replaces the tentative assignments in the midterm planning template. It describes the work each team member carried out for the AIE4902 capstone in June and July 2026.

| Team member | Responsibility | Selected work |
| --- | --- | --- |
| **Mingze Li** | **Computer vision and image recognition (YOLOv8n)** | [Image, video, and RTSP input](../../vision/src/input_sources.py), [detection](../../vision/src/detector.py), [seat-level ROI mapping](../../vision/src/pipeline.py), [timestamp-based state transitions](../../vision/src/state.py), and [storage adapters](../../vision/src/storage.py) |
| **Yuhang Zhou** | Frontend and visualization | [Streamlit dashboard](../src/dashboard/app.py), [student and administrator views](../src/dashboard/components.py), [seat map](../src/dashboard/seat_layout.py), and [dashboard tests](../tests/test_dashboard_components.py) |
| **Yujie Zhu** | Data engineering | [MySQL schemas](../../data-engineering/schema/), [simulated gate and seat data](../../data-engineering/data-generator/), and [SQL import scripts](../../data-engineering/data-import/) |

## Vision experiments and verification

Mingze Li prepared images and video frames for training, compared GPU fine-tuning runs with the original YOLOv8n, and retained the original model with separate confidence thresholds for people and belongings. The vision pipeline writes seat states to CSV, Redis, and MySQL and exports detection results as JSON.

- [Dataset preparation](../../vision/scripts/prepare_dataset.py) and [training code](../../vision/scripts/train_model.py)
- [Model comparison and limitations](../../vision/evaluation/FINAL_TRAINING_REPORT.md)
- [15 automated tests](../../vision/tests/test_core.py) for filtering, ROI matching, state transitions, timing, and output compatibility
- [Initial image recognition module](https://github.com/OwenLmz/AIE-4902-Project/commit/3a99c0963f3a6235e0b8217e414146b32df7c948) and [final seat recognition pipeline](https://github.com/OwenLmz/AIE-4902-Project/commit/043850871e6b842bf0bdca0aa5d45bd9a780f2e9)

The [acceptance record](../../FINAL_ACCEPTANCE.md) describes the checks the team completed and which live services remained untested. For the team's midterm development process, see the [tool-use disclosure](ai_tool_use_disclosure.md) and the [vision module's tool-use record](../midterm_report_latex/sections/09_ai_tool_use_disclosure.tex).
