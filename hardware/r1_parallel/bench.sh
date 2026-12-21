#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
out=$(realpath -m "${1:?directory}")
image=$(realpath "${2:?packed image directory}")
mkdir -p "$out"
unset QWEN_MAC QWEN_WIDE
export QWEN_TILE=1 QWEN_QUEUE=1 QWEN_FAST=1 QWEN_R1=1
source hardware/qwen_hbm/files.sh
for b in 1 2 4; do
    verilator -Wno-fatal --cc --build -j 3 --top-module r1_parallel -GBANKS=$b \
      --Mdir "$out/obj$b" -CFLAGS "-O3 -DBANK_COUNT=$b" "${sources[@]}" hardware/r1_parallel/bank.sv \
      --exe "$PWD/hardware/r1_parallel/bench.cpp" >"$out/build$b.log" 2>&1
    "$out/obj$b/Vr1_parallel" "$image" "$out/$b.bin" > "$out/$b.txt"
    cmp "$out/1.bin" "$out/$b.bin"
done
