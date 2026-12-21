#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
source hardware/qwen_hbm/files.sh
flags=()
cppflags=-O3
for flag in "${sources[@]}"; do
  if [[ $flag == -DQWEN_QUEUE || $flag == -DQWEN_WIDE || $flag == -DQWEN_R1 ]]; then cppflags+=" $flag"; fi
done
if [[ ${QWEN_TILE:-0} == 1 ]]; then cppflags+=" -DQWEN_TILE"; fi
if [[ ${QF_CSA:-0} == 1 ]]; then flags=(-DQF_CSA); fi
if [[ ${QWEN_ACTIVITY:-0} == 1 ]]; then
  cppflags+=" -DQWEN_ACTIVITY"
  flags+=(--trace-saif --timescale 1ns/1ps --trace-max-array 64)
fi
out=$(realpath -m "$1")
mkdir -p "$out"
verilator "${flags[@]}" --cc -Wno-fatal --top-module hbm_bank --Mdir "$out/obj" -CFLAGS "$cppflags" \
  "${sources[@]}" --exe "$PWD/hardware/qwen_hbm/bench.cpp"
make -j3 -C "$out/obj" -f Vhbm_bank.mk Vhbm_bank
