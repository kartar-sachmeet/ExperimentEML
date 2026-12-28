#!/usr/bin/env bash
# Replay identical AXI and output stalls on both layouts.
set -euo pipefail
out=$(realpath -m "${1:?scratch}")
mkdir -p "$out"
export QWEN_TILE=1 QWEN_QUEUE=1 QWEN_FAST=1 QWEN_R1=1
source hardware/qwen_hbm/files.sh
for variant in log8 direct32; do
    extra=()
    ports=${2:?Log8 ports}
    if [[ $variant == log8 ]]; then
        extra=(-DR1_LOG8 -CFLAGS -DR1_LOG8 hardware/r1_local/pe.sv hardware/r1_f2/log8/core.sv)
        if [[ ${R1_LOG8_V2:-0} == 1 ]]; then extra+=(-DR1_LOG8_K2); fi
    else
        [[ -n ${3:-} ]] || break
        ports=$3
    fi
    verilator --cc --build -j 3 -Wno-fatal --top-module r1_parallel -GBANKS=16 \
        --Mdir "$out/$variant" -DR1_DIRECT32 -CFLAGS "-DBANK_COUNT=16 -DR1_DIRECT32 -DR1_FULL_PROJECTIONS" \
        "${sources[@]}" "${extra[@]}" hardware/r1_parallel/bank.sv --exe "$PWD/hardware/r1_parallel/waves.cpp"
    "$out/$variant/Vr1_parallel" "$ports" "$out/$variant.bin" | tee "$out/$variant.txt"
done
