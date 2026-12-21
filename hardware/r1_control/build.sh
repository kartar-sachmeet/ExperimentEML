#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
out=$(realpath -m "${1:?build directory}")
mkdir -p "$out"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
verilator --cc -Wall -Wno-DECLFILENAME --top-module r1_control --Mdir "$tmp" -CFLAGS "-O3 -fPIC" hardware/r1_control/{kv,control}.sv
make -s -j3 -C "$tmp" -f Vr1_control.mk Vr1_control__ALL.a verilated.o verilated_threads.o
root=$(sed -n 's/^VERILATOR_ROOT *= *//p' "$tmp/Vr1_control.mk"|head -1)
g++ -I"$tmp" -I"$root/include" -I"$root/include/vltstd" -O3 -std=c++17 -fPIC -shared hardware/r1_control/driver.cpp "$tmp/Vr1_control__ALL.a" "$tmp/verilated.o" "$tmp/verilated_threads.o" -pthread -o "$out/control.so"
