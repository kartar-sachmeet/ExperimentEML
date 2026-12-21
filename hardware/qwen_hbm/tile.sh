#!/usr/bin/env bash
# Offline EML-only four-position study. Reuses an existing prepacked image.
set -euo pipefail
unset QWEN_R1
cd "$(dirname "$0")/../.."
checkpoint=$(realpath "${1:?checkpoint folder with unseen.dots}")
image=$(realpath "${2:?prepacked image}")
work=$(realpath -m "${3:?output directory}")
mkdir -p "$work"
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 HF_HUB_OFFLINE=1
export PYTHONPATH="$checkpoint/lib${PYTHONPATH:+:$PYTHONPATH}"
unset QWEN_FAST QWEN_FIXED_SINK QWEN_WIDE QWEN_QUEUE QF_CSA QWEN_MAC QWEN_ACTIVITY
export QWEN_TILE=1
h=hardware/qwen_hbm
py=.venv/bin/python
stage=${4:-all}
case $stage in
  sim|model|map|activity|collect|all) ;;
  *) echo "Unknown stage $stage" >&2; exit 2 ;;
esac
if [[ $stage == sim || $stage == all ]]; then
  "$py" -m experiments.eml_lm_scaling.qwen_hbm "$checkpoint" "$image" "$work"
  "$h/build.sh" "$work"
  "$work/obj/Vhbm_bank" "$work/cases.bin" "$image" --tile > "$work/tile.txt"
  "$work/obj/Vhbm_bank" "$work/cases.bin" "$image" --reuse > "$work/single.txt"
fi
if [[ $stage == model || $stage == all ]]; then
  "$py" -m experiments.eml_lm_scaling.qwen_hbm_inference "$image" "$work" --tile
fi
if [[ $stage == map || $stage == all ]]; then
  "$h/synth_native.sh" > "$work/area.json"
fi
if [[ $stage == activity || $stage == all ]]; then
  for variant in 0 1; do
    out="$work/trace$variant"
    QWEN_ACTIVITY=1 QWEN_TILE=$variant "$h/build.sh" "$out"
    QWEN_ACTIVITY_FILE="$out/bank.saif" "$out/obj/Vhbm_bank" "$work/cases.bin" "$image" > "$out/activity.txt"
  done
fi
if [[ $stage == collect || $stage == all ]]; then
  "$py" -m experiments.eml_lm_scaling.qwen_tile "$work" > "$work/qwen_tile.json"
fi
