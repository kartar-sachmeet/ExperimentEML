#!/usr/bin/env bash
# From repository root with OpenROAD, Yosys and Icarus on PATH.
set -euo pipefail
base=$(realpath "${1:?fixed comparison root}")
out=$(realpath -m "${2:?fresh activity scratch directory}")
mkdir "$out"
export TMPDIR="$out" OMP_NUM_THREADS=4
export TILE_LIB="${TILE_LIB:?Nangate45 Liberty}"
echo "8d540a4d4cf6d09d27c87ad067857a9c0c2eeb023ab7a56e058cd3113db4e9b1  $TILE_LIB" | sha256sum -c -
src="$PWD/hardware/r1_tile"
PYTHONPATH=. "${PYTHON:-python3}" "$src/activity_vectors.py" "$out"
yosys -p "read_liberty -ignore_miss_func -ignore_miss_dir \"$TILE_LIB\"; write_verilog -noattr \"$out/cells.v\"" > "$out/models.log"
modes=(log8 int8)
case ${3:-dots8} in
    dots8) ;;
    four) modes+=(bf16 lse) ;;
    *) echo "Expected dots8 or four" >&2; exit 2 ;;
esac
for mode in "${modes[@]}"; do
    export TILE_DIR="$base/$mode"
    test -f "$TILE_DIR/global.ok"
    echo "521df813bf4da9d7400df33e3f680c9a328cc720830dbfca1188083741503fa5  $TILE_DIR/setRC.tcl" | sha256sum -c -
    (
        cd "$out/$mode"
        openroad -no_init -threads 4 -exit "$src/export_activity.tcl" > export.log
        iverilog -g2012 -s tb -o sim "$src/activity_tb.sv" gates.v ../cells.v
        for policy in reuse4 reload; do
            (
                cd "$policy"
                vvp ../sim | tee sim.log
                # Shift only timestamps to exclude warmup from the VCD timebase.
                LC_ALL=C awk '/^#[0-9]+$/ {if (!start) start=substr($0,2); print "#" (substr($0,2)-start); next} {print}' gate.vcd > normalized.vcd
                mv normalized.vcd gate.vcd
                TILE_STAGE=activity openroad -no_init -threads 4 -exit "$src/physical.tcl" > power.log
                grep -E '^Annotated|^Total ' power.log
            )
        done
    )
done
"${PYTHON:-python3}" "$src/activity_report.py" "$out" "${modes[@]}" > "$out/activity.json"
