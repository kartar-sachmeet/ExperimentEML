#!/usr/bin/env bash
# Reuse the verified serial build and its constants, CPU oracle and area report.
set -euo pipefail
cd "$(dirname "$0")/../.."
image=$(realpath "${1:?packed image directory}")
serial=$(realpath "${2:?paged serial build directory}")
fixture=$(realpath "${3:?directory with constants.bin and gold.json}")
out=$(realpath -m "${4:?new output directory}")
mkdir -p "$out/all"
export R1_PAGED=1 R1_SHARED=1 R1_BANKS=4
hardware/r1_parallel/bench.sh "$out/bank" "$image"
hardware/r1_system/probe.sh "$serial" serial 2>"$out/serial.log"
hardware/r1_system/build.sh "$out/all"
hardware/r1_system/probe.sh "$out/all" shared 2>"$out/shared.log"
hardware/r1_system/build.sh "$out/all" map >"$out/map.log" 2>&1
"$out/all/obj/Vr1_system" "$image" "$fixture/constants.bin" "$out/all/out.bin" 1 2 >"$out/all/full.log" 2>&1
.venv/bin/python -m hardware.r1_parallel.evidence "$out" "$serial" "$fixture/gold.json" >"$out/report.json"
