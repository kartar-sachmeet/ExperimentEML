#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
out=$(realpath -m "${1:?scratch}")
mkdir -p "$out"
unset QWEN_MAC QWEN_WIDE
export QWEN_TILE=1 QWEN_QUEUE=1 QWEN_FAST=1 QWEN_R1=1
source hardware/qwen_hbm/files.sh
for banks in 16 2; do
    flags=()
    image=${2:?original image}
    if [[ $banks == 16 ]]; then
        image=${3:?packed ports}
        flags=(-DR1_DIRECT32 -CFLAGS -DR1_DIRECT32)
    fi
    verilator -Wno-fatal --cc --build -j 2 --top-module r1_parallel -GBANKS=$banks \
        --Mdir "$out/obj$banks" -CFLAGS "-O2 -DBANK_COUNT=$banks" "${flags[@]}" \
        "${sources[@]}" hardware/r1_parallel/bank.sv --exe "$PWD/hardware/r1_parallel/waves.cpp" \
        >"$out/build$banks.log" 2>&1
    "$out/obj$banks/Vr1_parallel" "$image" "$out/$banks.bin" | tee "$out/$banks.txt"
done
cmp "$out/2.bin" "$out/16.bin"
sha256sum "$out/16.bin"
