#!/usr/bin/env bash
set -euo pipefail

# 1-hour RTX 4090 Async Identity Mining entrypoint (GPU producer + CPU Arb/Judge workers).
DURATION_S="${DURATION_S:-3600}"
DEVICE="${DEVICE:-cuda}"
OUT_DIR="${OUT_DIR:-/outputs}"
WORKERS="${WORKERS:-0}"
AUTO_STOP_FLAG=""
if [ "${AUTO_STOP_POD:-1}" = "1" ]; then
  AUTO_STOP_FLAG="--auto-stop-pod"
fi

mkdir -p "$OUT_DIR"
python3 -m pip install --quiet -e . mpmath "python-flint>=0.9"
python3 -c "import torch; print('torch=', torch.__version__, 'cuda=', torch.cuda.is_available(), torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'cpu')"

python3 -u -m experiments.exp13_runpod_async_miner \
  --duration-s "$DURATION_S" \
  --device "$DEVICE" \
  --workers "$WORKERS" \
  --out-dir "$OUT_DIR" \
  $AUTO_STOP_FLAG \
  2>&1 | tee "$OUT_DIR/exp13_runpod.log"
