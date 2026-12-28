#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
out=$(realpath -m "${1:?scratch directory}")
image=$(realpath "${2:?image directory}")
fixture=$(realpath "${3:?fixture directory}")
mkdir -p "$out"
extra=()
banks=2
if [[ ${R1_DIRECT32:-0} == 1 ]]; then
    export R1_SHORT=1 R1_BUFFERED=0
    banks=16
    extra=(-DR1_HBM32 -CFLAGS "-DR1_DIRECT32 -DR1_HBM32" hardware/r1_f2/direct32.sv)
    if [[ ${R1_LOG8:-0} == 1 ]]; then extra+=(-CFLAGS -DR1_LOG8); fi
    if [[ ${R1_LOG8_V2:-0} == 1 ]]; then extra+=(-CFLAGS -DR1_LOG8_V2); fi
elif [[ ${R1_HBM32:-0} == 1 ]]; then
    export R1_SHORT=1 R1_BUFFERED=0
    extra=(-DR1_HBM32 -CFLAGS -DR1_HBM32 hardware/r1_f2/hbm32.sv)
fi
R1_PAGED=1 R1_SHARED=1 R1_BANKS="$banks" hardware/r1_system/build.sh "$out" f2-list >"$out/files"
verilator "${extra[@]}" --cc --build -j 3 -Wno-fatal --top-module r1_f2_atg --Mdir "$out/obj" \
    -CFLAGS "-O3 -march=native" -f "$out/files" hardware/r1_f2/{bridge,atg}.sv \
    --exe "$PWD/hardware/r1_f2/atg.cpp"
run=("$out/obj/Vr1_f2_atg" "$image" "$fixture/constants.bin")
"${run[@]}" rom-error
"${run[@]}" weight-error
"${run[@]}"
