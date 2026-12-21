#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
out=$(realpath -m "${1:?scratch directory}")
mkdir -p "$out"
verilator --cc --build -j 3 --Mdir "$out/unit" --top-module r1_hbm32 \
    hardware/r1_f2/hbm32.sv --exe "$PWD/hardware/r1_f2/check_hbm32.cpp"
"$out/unit/Vr1_hbm32"
if [[ ${2:-} == map ]]; then
    R1_PAGED=1 R1_SHARED=1 R1_BANKS=2 R1_SHORT=1 R1_BUFFERED=0 \
        hardware/r1_system/build.sh "$out" f2-list >"$out/files"
    yosys -p "read_slang -j 1 --top r1_f2_atg -DR1_HBM32 $(paste -sd' ' "$out/files") \
        hardware/r1_f2/bridge.sv hardware/r1_f2/hbm32.sv hardware/r1_f2/atg.sv; hierarchy -check -top r1_f2_atg; proc; opt; check -assert; \
        select -assert-none t:\$mul t:\$macc t:\$div t:\$mod t:\$pow" >"$out/core.log"
    yosys -p "read_slang --top r1_hbm32 hardware/r1_f2/hbm32.sv; \
        synth_xilinx -family xcup -top r1_hbm32 -flatten -noiopad; check -assert; \
        select -assert-none t:DSP48E1 t:DSP48E2; tee -q -o \"$out/ports.json\" stat -json" >"$out/ports.log"
fi
