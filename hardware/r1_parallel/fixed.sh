#!/usr/bin/env bash
# Two independent system builds, one common CPU oracle. Use a fresh directory.
set -euo pipefail
cd "$(dirname "$0")/../.."
image=$(realpath "${1:?packed channel directory}")
fixture=$(realpath "${2:?fixture directory}")
out=$(realpath -m "${3:?new scratch directory}")
mkdir "$out"
export R1_PAGED=1 R1_SHARED=1
py=.venv/bin/python
"$py" -m hardware.r1_f2.stage "$image" "$fixture" >"$out/plan.json"
for width in 64 128; do
    export R1_BANKS=$((width/32))
    dir=$out/$width
    hardware/r1_system/build.sh "$dir" >"$out/build-$width.log" 2>&1
    hardware/r1_system/build.sh "$dir" map >"$out/map-$width.log" 2>&1
    "$dir/obj/Vr1_system" "$image" "$fixture/constants.bin" "$dir/out.bin" 1 2 \
        --fixed-64 >"$dir/full.log" 2>&1
done
"$py" -m hardware.r1_parallel.fixed "$out" "$fixture/gold.json" >"$out/report.json"
