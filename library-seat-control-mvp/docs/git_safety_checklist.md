# Git checklist for the course prototype

This midterm checklist covers the application directory. The [current application guide](../README.md) describes the final setup.

## Files to keep in the repository

- Source code, tests, and fixtures under `src/` and `tests/`
- The example seat layout, simulated gate traffic, and mock JSON outputs needed for the dashboard demo
- Database schemas, import scripts, and synthetic data
- Project guides, requirements files, and midterm working documents

## Files to keep local

- Python environments, cache directories, editor settings, and tool backups
- Credentials, local environment files, and Streamlit secrets. Use `.env.example` for configuration examples.
- Model weights, camera footage, raw or private datasets, real gate logs, and personally identifiable records

## Review before committing

1. Confirm that the files under `output/` contain only simulated results.
2. Check the example camera IDs and seat polygons in `src/data/seats.json`. Keep private camera information out of the repository.
3. Verify that `src/data/gate_flow.csv` and `seat_status_simulation.csv` contain only synthetic data.
4. Review ignored files and the staged diff before committing.

```bash
git status --ignored
git diff --cached --stat
git diff --cached
```
