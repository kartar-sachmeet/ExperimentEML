#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
out=$(realpath -m "${1:?scratch directory}")
mkdir -p "$out"
R1_PAGED=1 R1_SHARED=1 R1_BANKS=2 R1_SHORT=1 R1_BUFFERED=1 hardware/r1_system/build.sh "$out" f2-list >"$out/files"
yosys -p "read_slang -j 1 --top r1_f2_atg $(paste -sd' ' "$out/files") hardware/r1_f2/bridge.sv hardware/r1_f2/atg.sv; hierarchy -check -top r1_f2_atg; proc; opt; check -assert; select -assert-none t:\$mul t:\$macc t:\$div t:\$mod t:\$pow; synth_xilinx -family xcup -top r1_f2_atg -flatten -noiopad; check -assert; select -assert-none t:DSP48E1 t:DSP48E2; tee -q -o \"$out/map.json\" stat -json" >"$out/map.log"
