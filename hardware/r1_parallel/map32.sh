#!/usr/bin/env bash
# Estimate the complete direct32 ATG before shell and clock crossings.
set -euo pipefail
cd "$(dirname "$0")/../.."
out=$(realpath -m "${1:?scratch directory}")
mkdir -p "$out"
R1_PAGED=1 R1_SHARED=1 R1_BANKS=16 R1_SHORT=1 R1_BUFFERED=0 \
    hardware/r1_system/build.sh "$out" f2-list >"$out/files"
yosys -p "read_slang --best-effort-hierarchy -j 1 --top r1_f2_atg -DR1_HBM32 $(paste -sd' ' "$out/files") \
    hardware/r1_f2/bridge.sv hardware/r1_f2/direct32.sv hardware/r1_f2/atg.sv; \
    hierarchy -check -top r1_f2_atg; proc; opt; check -assert; \
    select -assert-none t:\$mul t:\$macc t:\$div t:\$mod t:\$pow; \
    synth_xilinx -family xcup -top r1_f2_atg -noiopad; check -assert; \
    select -assert-none t:DSP48E1 t:DSP48E2; tee -q -o \"$out/area.json\" stat -json" >"$out/map.log"
