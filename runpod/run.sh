#!/usr/bin/env bash
set -euo pipefail
# A100 Stage-1 run. Override via env: TARGET, MAX_DEPTH, MAX_FRONTIER_ROWS,
# MAX_HOST_RAM_MB, WALL_CLOCK_S, OUT_DIR.
TARGET="${TARGET:-x_plus_1}"
MAX_DEPTH="${MAX_DEPTH:-8}"
MAX_FRONTIER_ROWS="${MAX_FRONTIER_ROWS:-50000000}"
MAX_HOST_RAM_MB="${MAX_HOST_RAM_MB:-200000}"
WALL_CLOCK_S="${WALL_CLOCK_S:-7200}"
OUT_DIR="${OUT_DIR:-/outputs}"
mkdir -p "$OUT_DIR"
python3 -c "import torch; print('cuda?', torch.cuda.is_available(), torch.cuda.get_device_name(0) if torch.cuda.is_available() else '')"
python3 -m experiments.exp5_gpu_search \
  --target "$TARGET" --max-depth "$MAX_DEPTH" \
  --max-frontier-rows "$MAX_FRONTIER_ROWS" \
  --max-host-ram-mb "$MAX_HOST_RAM_MB" \
  --wall-clock-s "$WALL_CLOCK_S" \
  --out-dir "$OUT_DIR"
