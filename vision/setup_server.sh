#!/usr/bin/env bash
set -euo pipefail

MODULE_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
ROOT="${1:-$(dirname -- "$MODULE_DIR")}"
PYTHON="${PYTHON:-python3}"

# Use the renamed repository layout, with support for the older GPU checkout.
ALGO="$MODULE_DIR"
if [[ -f "$ROOT/vision/requirements-server.txt" ]]; then
  ALGO="$ROOT/vision"
elif [[ -f "$ROOT/image_algorithm/requirements-server.txt" ]]; then
  ALGO="$ROOT/image_algorithm"
fi

"$PYTHON" -m venv --clear --system-site-packages "$ROOT/.venv"
"$ROOT/.venv/bin/python" -m pip install --upgrade pip
"$ROOT/.venv/bin/python" -m pip install -r "$ALGO/requirements-server.txt"
"$ROOT/.venv/bin/python" -m pip install --no-deps ultralytics-thop==2.0.20 ultralytics==8.3.0
"$ROOT/.venv/bin/python" -c 'import torch, cv2, numpy, ultralytics; x=torch.ones(2).cuda(); print(torch.__version__, torch.cuda.is_available(), x.sum().item()); print(cv2.__version__, numpy.__version__, ultralytics.__version__)'
