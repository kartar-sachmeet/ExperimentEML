#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/../.."
out=$(realpath -m "$1")
mkdir -p "$out"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
verilator --cc -Wno-fatal --top-module stream --Mdir "$tmp" -CFLAGS "-O3 -fPIC" \
   hardware/qwen_fixed/qf_pe.v hardware/qwen_stream/stream.sv
make -s -j3 -C "$tmp" -f Vstream.mk Vstream__ALL.a verilated.o verilated_threads.o
root=$(sed -n 's/^VERILATOR_ROOT *= *//p' "$tmp/Vstream.mk"|head -1)
g++ -I"$tmp" -I"$root/include" -I"$root/include/vltstd" -O3 -std=c++17 -fPIC -shared \
 hardware/qwen_stream/executor.cpp "$tmp/Vstream__ALL.a" "$tmp/verilated.o" "$tmp/verilated_threads.o" -pthread -o "$out/stream.so"
