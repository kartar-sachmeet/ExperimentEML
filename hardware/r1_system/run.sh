#!/usr/bin/env bash
# Build a sparse fixture outside the source tree, run and verify both decisions.
set -euo pipefail
cd "$(dirname "$0")/../.."
checkpoint=$(realpath "${1:?local checkpoint directory}")
image=$(realpath "${2:?packed channel directory}")
out=$(realpath -m "${3:?build directory}")
mkdir -p "$out"
unset R1_BANKS R1_SHARED
export R1_PAGED=1 HF_HUB_OFFLINE=1
py=.venv/bin/python
"$py" -m hardware.r1_system.fixture "$checkpoint" "$image" "$out"
hardware/r1_system/build.sh "$out"
"$out/obj/Vr1_system" "$image" "$out/constants.bin" "$out/out.bin" 1 2 >"$out/full.log" 2>&1
hardware/r1_system/probe.sh "$out"
"$py" -m hardware.r1_system.evidence "$out" "$out/gold.json" >"$out/report.json"
