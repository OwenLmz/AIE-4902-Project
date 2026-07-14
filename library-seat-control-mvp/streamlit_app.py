"""Streamlit Community Cloud entry point for the library seat-control MVP."""

from __future__ import annotations

import os
import runpy
import sys
from pathlib import Path


APP_DIR = Path(__file__).resolve().parent
APP_MODULE = APP_DIR / "src" / "dashboard" / "app.py"


def main() -> None:
    os.chdir(APP_DIR)
    app_dir = str(APP_DIR)
    if app_dir not in sys.path:
        sys.path.insert(0, app_dir)
    runpy.run_path(str(APP_MODULE), run_name="__main__")


if __name__ == "__main__":
    main()
