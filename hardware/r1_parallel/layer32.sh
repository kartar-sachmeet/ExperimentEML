#!/usr/bin/env bash
# The same first-layer boundary for the vector and scalar short executors.
set -euo pipefail
cd "$(dirname "$0")/../.."
out=$(realpath -m "${1:?scratch}")
image=$(realpath "${2:?packed ports}")
fixture=$(realpath "${3:?directory with constants.bin and gold.json}")
export R1_PAGED=1 R1_SHORT=1 R1_SHARED=1 R1_BANKS=16
for vector in 1 0; do
    dir="$out/v$vector"
    mkdir -p "$dir"
    R1_VECTOR=$vector bash hardware/r1_system/build.sh "$dir" >"$dir/build.log" 2>&1
    "$dir/obj/Vr1_system" "$image" "$fixture/constants.bin" "$dir/out.bin" 1 2 --first-layer |tee "$dir/full.log"
    python3 -m hardware.r1_parallel.direct_report "$dir" "$fixture/gold.json" --progress
done
cmp "$out/v1/out.bin" "$out/v0/out.bin"
