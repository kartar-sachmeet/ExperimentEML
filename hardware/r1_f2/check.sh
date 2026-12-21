#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
out=$(realpath -m "${1:?scratch directory}")
mkdir -p "$out"
verilator --cc --build -j 3 --Mdir "$out/rom" --top-module r1_f2_rom \
    hardware/r1_f2/rom.sv --exe "$PWD/hardware/r1_f2/check_rom.cpp"
"$out/rom/Vr1_f2_rom"
R1_PAGED=1 R1_SHARED=1 R1_BANKS=2 hardware/r1_system/build.sh "$out" f2-check
