#!/usr/bin/env bash
# Run from the repository root. Keep scratch images outside version control.
set -euo pipefail
cd "$(dirname "$0")/../.."
checkpoint=$(realpath "${1:?R1 checkpoint}")
image=$(realpath -m "${2:?striped weight directory}")
build=$(realpath -m "${3:?build directory}")
mkdir -p "$build"
unset QWEN_MAC QF_CSA QWEN_WIDE QWEN_ACTIVITY
export QWEN_TILE=1 QWEN_QUEUE=1 QWEN_FAST=1 QWEN_R1=1 HF_HUB_OFFLINE=1
export OMP_NUM_THREADS=5 OPENBLAS_NUM_THREADS=1
h=hardware/qwen_hbm
s=hardware/qwen_stream
py=.venv/bin/python
driver=experiments.eml_lm_scaling.r1_hbm
"$s/build.sh" "$build"
"$h/build.sh" "$build"
"$build/obj/Vhbm_bank" --check-preload
"$py" -m "$driver" prepare "$checkpoint" "$image" "$build"
case ${R1_CONTROL:-0} in
    0) mode=simulate ;;
    1) mode=control
       hardware/r1_control/build.sh "$build"
       hardware/r1_control/synth.sh > "$build/area.json" ;;
    *) echo 'R1_CONTROL must be 0 or 1' >&2; exit 2 ;;
esac
"$py" -m "$driver" "$mode" "$checkpoint" "$image" "$build"
"$s/check_synth.sh" > "$build/stream_area.json"
"$h/synth_native.sh" > "$build/hbm_area.json"
"$py" -m experiments.eml_lm_scaling.r1_hbm_evidence "$image" "$build" > "$build/r1_hbm.json"

if [[ $mode == control ]]; then
    "$py" -m experiments.eml_lm_scaling.r1_control_evidence "$image" "$build" > "$build/r1_control.json"
fi
