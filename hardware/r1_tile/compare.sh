#!/usr/bin/env bash
# Sequential fixed-mode comparison using the already mapped, matched builds.
set -euo pipefail
source_dir=$(realpath "${1:?baseline containing platform files and map/}")
out=$(realpath -m "${2:?new comparison directory}")
mkdir "$out"
export TILE_THREADS=4 OMP_NUM_THREADS=4
modes=(log8 int8 bf16 lse)
failed=0
for mode in "${modes[@]}"; do
    export TILE_DIR="$out/$mode" TILE_MODE="$mode"
    mkdir -p "$TILE_DIR/map"
    cp "$source_dir"/{NangateOpenCellLibrary.tech.lef,NangateOpenCellLibrary.macro.mod.lef,setRC.tcl,rcx_patterns.rules} "$TILE_DIR/"
    cp "$source_dir/map/$mode".{v,log} "$TILE_DIR/map/"
    echo "Starting $mode"
    if hardware/r1_tile/run_physical.sh floorplan place cts global > "$TILE_DIR/run.log" 2>&1; then
        touch "$TILE_DIR/global.ok"
        tail -5 "$TILE_DIR/global.log"
    else
        tail -8 "$TILE_DIR/run.log" >&2
        failed=1
    fi
done
for mode in "${modes[@]}"; do
    export TILE_DIR="$out/$mode" TILE_MODE="$mode"
    [[ -f "$TILE_DIR/global.ok" ]] || continue
    echo "Power $mode"
    if hardware/r1_tile/run_physical.sh power >> "$TILE_DIR/run.log" 2>&1; then
        touch "$TILE_DIR/power.ok"
        tail -4 "$TILE_DIR/power.log"
    else
        tail -8 "$TILE_DIR/run.log" >&2
        failed=1
    fi
done
exit "$failed"
