#!/usr/bin/env bash
# Offline integrated bank study. Inputs are the checked model and unseen.dots.
set -euo pipefail
unset QWEN_R1
cd "$(dirname "$0")/../.."
checkpoint=$(realpath "${1:?specify checkpoint directory}")
work=$(realpath -m "${2:?specify work directory}")
mkdir -p "$work"
image="$work/image"
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 HF_HUB_OFFLINE=1
export PYTHONPATH="$checkpoint/lib${PYTHONPATH:+:$PYTHONPATH}"
unset QWEN_FAST QWEN_FIXED_SINK QWEN_WIDE QWEN_QUEUE QF_CSA QWEN_MAC QWEN_TILE QWEN_ACTIVITY
py=.venv/bin/python
h=hardware/qwen_hbm
case "${3:-all}" in
  image|sim|decode|map|collect|all) ;;
  *) echo "usage: $0 CHECKPOINT_DIR WORK_DIR [image|sim|decode|map|collect|all]" >&2; exit 2 ;;
esac
stage=${3:-all}
if [[ $stage == image || $stage == all ]]; then
  "$py" -m experiments.eml_lm_scaling.qwen_prepacked "$image" --convert "$checkpoint"
  "$py" -m experiments.eml_lm_scaling.qwen_prepacked "$image"
  "$py" -m experiments.eml_lm_scaling.qwen_hbm "$checkpoint" "$image" "$work"
fi
if [[ $stage == sim || $stage == all ]]; then
  "$h/build.sh" "$work"
  QF_CSA=1 "$h/build.sh" "$work/csa"
  for variant in "$work" "$work/csa"; do
    "$variant/obj/Vhbm_bank" "$work/cases.bin" "$image" > "$variant/final.txt"
  done
  cmp "$work/final.txt" "$work/csa/final.txt"
  "$h/timing/check_interp.sh" > "$work/interp.txt"
fi
if [[ $stage == decode || $stage == all ]]; then
  "$py" -m experiments.eml_lm_scaling.qwen_hbm_inference "$image" "$work"
fi
if [[ $stage == map || $stage == all ]]; then
  "$h/timing/paths.sh" gates > "$work/paths.log"
  QF_CSA=1 "$h/timing/paths.sh" gates > "$work/csa-paths.log"
  "$h/synth.sh" > "$work/area.json"
fi
if [[ $stage == collect || $stage == all ]]; then
  "$py" -m experiments.eml_lm_scaling.qwen_hbm_evidence "$work" > "$work/qwen_hbm.json"
fi
