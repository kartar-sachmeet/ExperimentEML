#!/usr/bin/env bash
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export PYTHONPATH="$PWD"
src=$PWD/hardware/r1_tile
python=$PWD/.venv/bin/python
base=$HOME/.local/share/r1-array
export TILE_LIB=$base/20261219-eco3/cells.lib
export PLATFORM=$base/20261219-eco3
export TMPDIR=/tmp
disk=/run/media/sachmeet/SSB
root=$disk/R1-20261220/array-power
guard() {
    while (( $(awk '/MemAvailable/ {print $2}' /proc/meminfo) < 20971520 )); do sleep 15; done
    mountpoint -q "$disk"
    (( $(du -sb "$root" | cut -f1) < 19000000000 ))
}
ulimit -c 0
ulimit -f 3906250
mountpoint -q "$disk"
mkdir -p "$root"
guard
mode=${1:?mode}
case $mode in
 log8) input=$PLATFORM; record=log8-direct-eco; fmt=0;;
 int8) input=$base/20261220-matched-eco/int8-direct; record=int8-repaired; fmt=1;;
 bf16)
    input=$disk/R1-20261220/bf16-final/results
    test -f "$input/verified.done"
    (cd "$input"; sha256sum -c archive.sha256)
    record=bf16-repaired
    fmt=2;;
 *) exit 2;;
esac
echo "8d540a4d4cf6d09d27c87ad067857a9c0c2eeb023ab7a56e058cd3113db4e9b1  $TILE_LIB" | sha256sum -c -
echo "521df813bf4da9d7400df33e3f680c9a328cc720830dbfca1188083741503fa5  $PLATFORM/setRC.tcl" | sha256sum -c -
test -f "$input/extract.done"
test -f "$input/extract.limits"
test ! -s "$input/extract.limits"
for check in 'route + router DRC' annotation 'max slack and TNS' 'min slack and TNS' 'net antenna' 'pin antenna' VDD VSS 'electrical violations 0'; do
    grep -Fx "PASS $check" "$input/verification.log"
done
record=$src/reports/array/$record.txt
if [[ $mode == bf16 && ! -e "$record" ]]; then
    # First measurement uses the completed repair archive before publication.
    record=$input/bf16-repaired.txt
fi
test -s "$record"
grep -Fx 'PASS electrical violations 0' "$record"
spef_check=$(grep -E '^PASS SPEF ([1-9][0-9]*)/\1$' "$input/verification.log")
grep -Fx "$spef_check" "$record"
if [[ -e $root/$mode ]]; then
    output=$(mktemp -d "$root/$mode.XXXXXXXX")
else
    output=$root/$mode
    mkdir "$output"
fi
echo "array evidence $output"
cd "$output"
for file in route.odb route.spef; do
    expected=$(grep -E "^[a-f0-9]{64}  $file$" "$record" | tail -1)
    test -n "$expected"
    grep -Fx "$expected" "$input/$file.sha256" >> inputs.sha256
    guard
    zstd --single-thread -dc "$input/$file.zst" > "$file"
    echo "$expected" | sha256sum -c -
done
guard
WORK=$(mktemp -d /tmp/r1-activity.XXXXXXXX)
export WORK
echo "scratch $WORK"
export TRACE=$WORK/gate.vcd
store_file() {
    guard
    dd if="$WORK/$1" of="$1" bs=2M status=none conv=excl
    cmp "$WORK/$1" "$1"
    rm "$WORK/$1"
}
"$python" -c 'from pathlib import Path; from hardware.r1_tile.array_bench import fixture; import sys; fixture(Path.cwd(),int(sys.argv[1]))' "$fmt"
yosys -p "read_liberty -ignore_miss_func -ignore_miss_dir $TILE_LIB; write_verilog -noattr cells.v" > models.log
guard
sed 's|$::env(TILE_DIR)/global.odb|$::env(ODB)|' "$src/export_activity.tcl" > export.tcl
(export ODB=$PWD/route.odb; script=$PWD/export.tcl; cd "$WORK"; openroad -no_init -threads 1 -exit "$script") > export.log
store_file pins.txt
store_file gates.v
guard
width=8
trace_limit=2300000
if [[ $mode == bf16 ]]; then
    width=16
    trace_limit=3906250
fi
iverilog -g2012 -s tb -Ptb.W="$width" -o "$WORK/sim" "$src/array_activity_tb.sv" gates.v cells.v
echo "compiled"
guard
cp *.hex "$WORK/"
(cd "$WORK"; ulimit -f "$trace_limit"; vvp sim) | tee sim.log
rm "$WORK/sim" "$WORK"/*.hex
raw=$TRACE
# A large future trace must not coexist with a second full copy on tmpfs.
if (( $(stat -c%s "$raw") > 2355200000 )); then
    export TRACE=$PWD/normalized.vcd
else
    export TRACE=$WORK/normalized.vcd
fi
guard
# Keep the exact 785-cycle window, shifting only the absolute origin.
(ulimit -f "$trace_limit"; LC_ALL=C awk '/^#[0-9]+$/ {if (!start) start=substr($0,2); print "#" (substr($0,2)-start); next} {print}' "$raw" > "$TRACE")
rm "$raw"
guard
sed -n '/^create_clock /,/^set_global_routing_layer_adjustment /p' "$src/physical.tcl" > constraints.tcl
echo "0699bf00007f51c4ddb7789d66287ef8dcadefac46204fea31f7b72862d771b1  constraints.tcl" | sha256sum -c -
openroad -no_init -threads 1 -exit "$src/array_activity.tcl" > power.log
tail -16 power.log
store_file annotation.rpt
store_file coverage.txt
LC_ALL=C sort --parallel=1 annotation.rpt > "$WORK/current"
LC_ALL=C sort --parallel=1 "$input/annotation.rpt" > "$WORK/reference"
cmp "$WORK/current" "$WORK/reference"
rm "$WORK/current" "$WORK/reference"
guard
"$python" "$src/array_activity.py" "$mode" "$TRACE" > result.json
cat result.json
guard
zstd --single-thread -2 "$TRACE" -o gate.vcd.zst
zstd --single-thread -dc gate.vcd.zst | cmp - "$TRACE"
rm "$TRACE"
rmdir "$WORK"
