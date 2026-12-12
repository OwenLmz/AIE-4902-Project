#!/usr/bin/env bash
set -euo pipefail

MODULE_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
ROOT="${AIE4902_ROOT:-$(dirname -- "$MODULE_DIR")}"
PY="$ROOT/.venv/bin/python"
ALGO="$MODULE_DIR"
if [[ -f "$ROOT/vision/scripts/auto_label.py" ]]; then
  ALGO="$ROOT/vision"
elif [[ -f "$ROOT/image_algorithm/scripts/auto_label.py" ]]; then
  ALGO="$ROOT/image_algorithm"
fi
DATA="$ALGO/datasets/seat_final"
TEACHER_WEIGHTS="${AIE4902_TEACHER_WEIGHTS:-/root/yolov8x.pt}"
MODE="${1:-smoke}"

"$PY" "$ALGO/scripts/auto_label.py" \
  --dataset "$DATA" --teacher "$TEACHER_WEIGHTS" --device 0 --image-size 960 --save-review
"$PY" "$ALGO/scripts/validate_dataset.py" --dataset "$DATA"

if [[ "$MODE" == "smoke" ]]; then
  "$PY" "$ALGO/scripts/train_model.py" \
    --data "$DATA/data.yaml" --image-size 640 --batch 8 \
    --stage-one-epochs 1 --total-epochs 2 --patience 2 --device 0 \
    --project "$ALGO/runs/smoke"
  exit 0
fi

if [[ ! -f "$DATA/REVIEW_COMPLETE" ]]; then
  echo "Full training blocked: review val/test labels, then create $DATA/REVIEW_COMPLETE" >&2
  exit 2
fi

for image_size in 640 960; do
  "$PY" "$ALGO/scripts/train_model.py" \
    --data "$DATA/data.yaml" --image-size "$image_size" --batch 16 \
    --stage-one-epochs 10 --total-epochs 100 --patience 20 --device 0 \
    --project "$ALGO/runs/seat_final"
done
