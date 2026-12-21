#!/usr/bin/env bash
# Reuse an existing qwen_prepacked image. All results stay under the work dir.
set -euo pipefail
unset QWEN_R1
cd "$(dirname "$0")/../.."
checkpoint=$(realpath "${1:?checkpoint folder with unseen.dots}")
image=$(realpath "${2:?prepacked image}")
work=$(realpath -m "${3:?output directory}")
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 HF_HUB_OFFLINE=1
export PYTHONPATH="$checkpoint/lib${PYTHONPATH:+:$PYTHONPATH}"
unset QWEN_FAST QWEN_FIXED_SINK QWEN_WIDE QWEN_QUEUE QF_CSA QWEN_MAC QWEN_TILE QWEN_ACTIVITY
h=hardware/qwen_hbm
study() {
  .venv/bin/python -m "experiments.eml_lm_scaling.qwen_$1" "${@:2}"
}
mkdir -p "$work"/{eml,mac}
study hbm "$checkpoint" "$image" "$work"
study mac "$checkpoint" "$image" "$work" "$work"
verilator --binary --timing --top-module mac_test --Mdir "$work/unit" -j 2 "$h/mac_bank.sv" "$h/mac_test.sv"
"$work/unit/Vmac_test"
study mac_replay "$checkpoint" "$image" "$work/mac"
for variant in eml mac; do
  out="$work/$variant"
  export QWEN_MAC=0
  fixture="$work/cases.bin"
  options=()
  if [[ $variant == mac ]]; then
    export QWEN_MAC=1
    fixture="$work/mac.bin"
    options+=(--mac)
  fi
  "$h/build.sh" "$out"
  "$out/obj/Vhbm_bank" "$fixture" "$image" > "$out/cold.txt"
  "$out/obj/Vhbm_bank" "$fixture" "$image" --reuse > "$out/warm.txt"
  study hbm_inference "$image" "$out" --reuse "${options[@]}"
  "$h/synth_native.sh" > "$out/area.json"
done
study reuse "$checkpoint" "$work" > "$work/qwen_reuse.json"
