#!/usr/bin/env bash
set -euo pipefail

ROOT="${AIE4902_ROOT:-/root/AIE4902-final}"
PY="$ROOT/.venv/bin/python"
ALGO="$ROOT/image_algorithm"
DATA="$ALGO/datasets/seat_final"
MODE="${1:-smoke}"

"$PY" "$ALGO/scripts/auto_label.py" \
  --dataset "$DATA" --teacher /root/yolov8x.pt --device 0 --image-size 960 --save-review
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
