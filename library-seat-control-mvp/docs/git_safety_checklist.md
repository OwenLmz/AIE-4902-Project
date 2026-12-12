# GitHub submit security check list

This catalogue is a organized copy of GitHub and contains only the documents required for the running, testing, documentation and presentation of the MVP project for the course.

## Excluded

- Local caches: `__pycache__/`, `*.pyc`, `.DS_Store`
- Local environment: `.venv/`, `venv/`
- Key Configuration: `.env`, `.env.*`, `.streamlit/secrets.toml`
- Models and large files: `*.pt`, `*.onnx`, video files, photo files
- Raw/private data: `data/raw/`, `data/private/`, `src/data/raw/`, `src/data/private/`
- Directory of Local Editors and Development Agents

## The content of the current reservation

- `src/`: Project Source Code
- `tests/`: unit test and test kit
- `docs/`: PRD, Technical Note, Operational Manual, Midterm Report
- `midterm_report_latex/`:midterm Report LaTeX Framework
- `output/*.json`: mock demonstration output without sensitive information to ensure Dashboard open box to run
- `src/data/`: Example seat layout and emulationentry dates CSV
- `README.md`, `requirements.txt`

## Before submitting

1. Confirms `output/*.json` for mock demonstration data only.
2. Confirms that `src/data/seats.json` polygon and `camera_id` do not contain real sensitive camera information.
3. Confirms that `src/data/gate_flow.csv` and `seat_status_simulation.csv` do not contain real person records.
4. Confirms that no real video, surveillance frame, real entries records, personal information, keys or model weights have been added.
5. View the files that will be submitted and ignored using `git status --ignored`.

## Suggested form for submission

Initialize Git:

```bash
cd github_submission/library-seat-control-mvp
git init
git status --ignored
git add README.md requirements.txt src tests docs midterm_report_latex output generate_sim_data.py import_simulation.sql library_schema_fixed.sql seat_status_simulation.csv ui-audit.md ui-refactor-plan.md INTEGRATION.md .gitignore
git status
```

Confirm that the list of documents is correct and will be followed by the list of documents.
