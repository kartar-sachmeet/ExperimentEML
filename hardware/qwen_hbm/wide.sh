#!/usr/bin/env bash
# Compare three multiplier-free versions with the same memory and sink schedule.
set -euo pipefail
unset QWEN_R1
cd "$(dirname "$0")/../.."
checkpoint=$(realpath "${1:?checkpoint with unseen.dots}")
image=$(realpath "${2:?prepacked image}")
work=$(realpath -m "${3:?output directory}")
stage=${4:-all}
variants=(base q32 q64)
report=qwen_wide
case ${5:-wide} in
  wide) export QWEN_FAST=0 ;;
  fast) export QWEN_FAST=1; variants=(q32 q64); report=qwen_fast ;;
  *) echo 'Select wide or fast' >&2; exit 2 ;;
esac
case $stage in
  sim|model|map|activity|collect|all) ;;
  *) echo 'Select sim, model, map, activity, collect or all' >&2; exit 2 ;;
esac
h=hardware/qwen_hbm
py=.venv/bin/python
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 HF_HUB_OFFLINE=1
export PYTHONPATH="$checkpoint/lib${PYTHONPATH:+:$PYTHONPATH}"
unset QF_CSA QWEN_MAC QWEN_ACTIVITY
export QWEN_TILE=1 QWEN_FIXED_SINK=1
mkdir -p "$work"
if [[ $report == qwen_fast && ( $stage == map || $stage == all ) ]]; then
  "$h/prove_align.sh"
  "$h/align_area.sh" "$work"
fi
if [[ $stage == sim || $stage == all ]]; then
  "$py" -m experiments.eml_lm_scaling.qwen_hbm "$checkpoint" "$image" "$work"
fi
for arm in "${variants[@]}"; do
  dir="$work/$arm"
  mkdir -p "$dir"
  export QWEN_QUEUE=0 QWEN_WIDE=0
  if [[ $arm != base ]]; then export QWEN_QUEUE=1; fi
  if [[ $arm == q64 ]]; then export QWEN_WIDE=1; fi
  if [[ $stage == sim || $stage == all ]]; then
    "$h/build.sh" "$dir"
    echo "$report" > "$dir/variant"
    "$dir/obj/Vhbm_bank" --check-preload > "$dir/shape.txt"
    for mode in tile reuse; do
      "$dir/obj/Vhbm_bank" "$work/cases.bin" "$image" "--$mode" > "$dir/$mode.txt"
    done
  fi
  # Prior full-model, activity and area control is in qwen_tile.json.
  if [[ $arm == base ]]; then continue; fi
  if [[ $stage == model || $stage == all ]]; then
    [[ $(cat "$dir/variant") == "$report" ]] || { echo "Wrong simulator variant" >&2; exit 2; }
    "$py" -m experiments.eml_lm_scaling.qwen_hbm_inference "$image" "$dir" --tile
  fi
  if [[ $stage == map || $stage == all ]]; then
    "$h/synth_native.sh" > "$dir/area.json"
  fi
  if [[ $stage == activity || $stage == all ]]; then
    QWEN_ACTIVITY=1 "$h/build.sh" "$dir/activity"
    QWEN_ACTIVITY_FILE="$dir/activity/bank.saif" "$dir/activity/obj/Vhbm_bank" \
      "$work/cases.bin" "$image" > "$dir/activity/activity.txt"
  fi
done
if [[ $stage == collect || $stage == all ]]; then
  "$py" -m experiments.eml_lm_scaling."$report" "$work" > "$work/$report.json"
fi
