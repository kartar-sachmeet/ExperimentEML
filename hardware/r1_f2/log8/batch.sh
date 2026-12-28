#!/usr/bin/env bash
set -euo pipefail
out=$(realpath -m "${1:?scratch}")
mkdir -p "$out"
export QWEN_TILE=1 QWEN_QUEUE=1 QWEN_FAST=1 QWEN_R1=1
source hardware/qwen_hbm/files.sh
for n in ${R1_BATCHES:-1 2 4}; do
    extra=()
    case $n in
        1) ;;
        2|4) extra=(-DR1_LOG8_BATCH -GBATCH=$n -CFLAGS "-DR1_LOG8_BATCH -DBATCH=$n") ;;
        *) exit 2 ;;
    esac
    verilator --cc --build -j 3 -Wno-fatal --top-module hbm_bank -GGROUPS=1 \
        --Mdir "$out/b$n" -DR1_DIRECT32 -DR1_LOG8 -DR1_LOG8_K2 "${extra[@]}" \
        "${sources[@]}" hardware/r1_local/pe.sv hardware/r1_f2/log8/core.sv \
        -CFLAGS "-mavx2 -fopenmp" -LDFLAGS -fopenmp \
        --exe "$PWD/hardware/r1_f2/log8/batch.cpp" "$PWD/experiments/eml_lm_scaling/r1_q14_kernel.cpp"
    OMP_NUM_THREADS=2 "$out/b$n/Vhbm_bank" | tee "$out/b$n.txt"
    if [[ $n != 1 ]]; then "$out/b$n/Vhbm_bank" reject | tee "$out/b$n.reject.txt"; fi
done
