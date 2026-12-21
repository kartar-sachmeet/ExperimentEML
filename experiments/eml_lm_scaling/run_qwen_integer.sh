#!/usr/bin/env bash
# Offline runner. Requires the checkpoint and optional dependencies from run_qwen_equivalence.sh.
set -euo pipefail
cd "$(dirname "$0")/../.."
dir=$(realpath "$1")
export PYTHONPATH="$dir/lib${PYTHONPATH:+:$PYTHONPATH}" HF_HUB_OFFLINE=1 OMP_NUM_THREADS=5 OPENBLAS_NUM_THREADS=1
py=.venv/bin/python
case "${2:-all}" in
  integer|bank|rtl|all) ;;
  *) echo "usage: $0 CHECKPOINT_DIR [integer|bank|rtl|all]" >&2; exit 2 ;;
esac
if [[ ${2:-all} == integer || ${2:-all} == all ]]; then
  for mode in smoke unseen regression long sequences; do
    "$py" -m experiments.eml_lm_scaling.qwen_integer "$dir" "$mode"
  done
  "$py" -m experiments.eml_lm_scaling.qwen_cached_integer "$dir"
  "$py" -m experiments.eml_lm_scaling.qwen_vectors "$dir/unseen.dots" "$dir/vectors"
  bash hardware/qwen_fixed/run.sh "$dir/vectors" > "$dir/vectors.log"
  tail -1 "$dir/vectors.log"
fi
if [[ ${2:-all} == bank || ${2:-all} == all ]]; then
  "$py" -m experiments.eml_lm_scaling.qwen_compact "$dir"
  "$py" -m experiments.eml_lm_scaling.qwen_bank "$dir" fixture
  for w in 34 14; do
    WEIGHT_BITS=$w bash hardware/qwen_stream/bank.sh "$dir"
    bash hardware/qwen_stream/check_bank.sh 1 "$w" > "$dir/area$w.json"
  done
  bash hardware/qwen_stream/check_bank.sh 4 14 > "$dir/area4x14.json"
  bash hardware/qwen_stream/check_bank.sh 32 14 > "$dir/area32x14.json"
  "$py" -m experiments.eml_lm_scaling.qwen_bank "$dir" report
  "$py" -m experiments.eml_lm_scaling.qwen_bank "$dir" compact
fi
if [[ ${2:-all} == rtl || ${2:-all} == all ]]; then
  bash hardware/qwen_stream/build.sh "$dir"
  bash hardware/qwen_stream/check_synth.sh > "$dir/synth.json"
  QWEN_STREAM_SO="$dir/stream.so" "$py" -m pytest -q tests/test_qwen_integer.py
  "$py" -m experiments.eml_lm_scaling.qwen_rtl "$dir"
  "$py" -m experiments.eml_lm_scaling.qwen_rtl "$dir" --isolated
fi
if [[ ${2:-all} == all ]]; then
  "$py" -m experiments.eml_lm_scaling.qwen_evidence "$dir" > "$dir/qwen_fixed.json"
fi
