#!/usr/bin/env bash
set -euo pipefail

ROOT="${1:-/root/AIE4902-final}"
PYTHON="${PYTHON:-python3}"

"$PYTHON" -m venv --clear --system-site-packages "$ROOT/.venv"
"$ROOT/.venv/bin/python" -m pip install --upgrade pip
"$ROOT/.venv/bin/python" -m pip install -r "$ROOT/image_algorithm/requirements-server.txt"
"$ROOT/.venv/bin/python" -m pip install --no-deps ultralytics-thop==2.0.20 ultralytics==8.3.0
"$ROOT/.venv/bin/python" -c 'import torch, cv2, numpy, ultralytics; x=torch.ones(2).cuda(); print(torch.__version__, torch.cuda.is_available(), x.sum().item()); print(cv2.__version__, numpy.__version__, ultralytics.__version__)'
