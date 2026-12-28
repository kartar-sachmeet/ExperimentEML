#!/usr/bin/env bash
# From the repo root, with fixtures in a dedicated writable scratch directory.
set -euo pipefail
root=$(realpath "${1:?scratch}")
platform=${2:-$HOME/.local/share/r1-array/20261219-eco3}
src=hardware/r1_tile
run() {
    docker run --rm --network none -u "$(id -u):$(id -g)" -v "$PWD:/repo:ro" \
        -v "$platform:/platform:ro" -v "$root:/work" -w /repo --entrypoint bash \
        ghcr.io/librelane/librelane:3.0.17 "$@"
}
cp "$platform/cells.lib" "$root/"
run "$src/v2_map.sh"
g++ -O3 -std=c++17 "$src/v2_replay.cpp" -o "$root/replay"
run -c 'iverilog -g2012 -s pe_v2_tb -o /work/pairs hardware/r1_tile/pe_v2{,_tb}.sv && vvp /work/pairs'
sed 's/r1_array #(.FORMAT(FORMAT))/r1_array_v2/' "$src/array_tb.sv" > "$root/tb.sv"
run -ec 'iverilog -g2012 -s array_tb -o /work/rtl hardware/r1_tile/{pe_v2,array_v2}.sv /work/tb.sv
    for trace in uniform real; do (cd /work/v2/$trace && vvp /work/rtl); done' | tee "$root/rtl.log"
for mode in log8 int8 bf16 v2; do
    dir=$root/$mode
    width=8
    if [[ $mode == bf16 ]]; then width=16; fi
    sed -E 's/^  (wire|output|input) signed /  \1 /' "$root/$mode-direct.v" > "$dir/structural.v"
    sed -n '/^create_clock /,/^set_load /p' "$src/physical.tcl" > "$dir/constraints.tcl"
    rm -f "$dir/gates.v"
    run -ec "cd /work/$mode
        yosys -p 'read_liberty -ignore_miss_func -ignore_miss_dir /work/cells.lib; write_verilog -noattr cells.v' > models.log
        openroad -no_init -threads 1 -exit /repo/$src/v2_power.tcl > export.log
        python3 /repo/$src/v2_lut.py"
    for trace in uniform real; do
        (cd "$dir"
         cp "$trace"/*.hex .
         ../replay "$width" > "$trace/sim.log"
         sha256sum normalized.vcd gates.v *.hex > "$trace/hashes")
        run -ec "cd /work/$mode && openroad -no_init -threads 1 -exit /repo/$src/v2_power.tcl" > "$dir/$trace/power.log"
        mv "$dir/normalized.vcd" "$dir/$trace/"
    done
done
