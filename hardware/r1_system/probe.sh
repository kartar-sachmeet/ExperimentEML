#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
out=$(realpath "${1:?paged build directory}")
obj=$out/obj
root=$(sed -n 's/^VERILATOR_ROOT *= *//p' "$obj/Vr1_system.mk"|head -1)
g++ -std=c++17 -O3 -pthread -I"$obj" -I"$root/include" -I"$root/include/vltstd" hardware/r1_system/probe.cpp "$obj"/{Vr1_system__ALL.a,verilated.o,verilated_threads.o} -o "$out/probe"
"$out/probe" 131072 1
"$out/probe" 128 2
if [[ ${2:-} == shared || ${2:-} == serial ]]; then
    for n in 2 16 128 512; do
        beats=$((128*(n-1)))
        if [[ $2 == serial ]]; then
            beats=$((3840*(n-1)))
            if [[ $n == 2 ]]; then beats=1152; fi
        fi
        "$out/probe" "$n" 0 "$beats" > "$out/heads-$n.txt"
    done
    exit
fi
for n in 16 128 512; do
    "$out/probe" "$n" 0 > "$out/$n.txt"
done
