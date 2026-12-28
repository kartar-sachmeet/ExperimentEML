#!/bin/bash
set -euo pipefail
if [[ ! -v R2_CONTAINER ]]; then
    mkdir -p "${WORK:?set WORK to scratch directory}"
    # The published v2 replay pins baseline files byte for byte. Apply
    # the synchronous option and routed replay support only in scratch.
    src=hardware/r2_tile
    mkdir -p "$WORK/src"
    cp "$src"/{tile.sv,cluster.sv,replay.cpp,lut.py} "$WORK/src/"
    patch --batch --fuzz=0 -p3 -d "$WORK/src" < "$src/sram.patch"
    for step in "$@"; do
        if [[ "$step" == replay ]]; then
            g++ -static -O3 -std=c++17 "$WORK/src/replay.cpp" -o "$WORK/replay"
        fi
    done
    exec docker run --rm --network none -u "$(id -u):$(id -g)" -e R2_CONTAINER=1 \
      -v "$PWD:/repo:ro" -v "$(realpath "$WORK"):/work" -w /work \
      -v "${PLATFORM:-$HOME/.local/share/r1-array/20261219-eco3}:/p:ro" \
      -v "${MACROS:-/tmp/r2-sram-macros}:/m:ro" --entrypoint bash \
      ghcr.io/librelane/librelane:3.0.17 /repo/hardware/r2_tile/run_sram_pnr.sh "$@"
fi
s=/repo/hardware/r2_tile
files="/repo/hardware/r1_local/pe.sv /work/src/tile.sv $s/vector.sv /work/src/cluster.sv $s/sram_top.sv"
sha256sum -c <<'HASH'
2d88d8204b5990182efad59f783c62253395a7a11c60b2c998a0b0088f496f62  /m/fakeram45_512x64.lef
52bec9c35e3ed922459e336aa0e3f9a9e90c1caff6a6d9fff1743902e00e5dce  /m/fakeram45_512x64.lib
8d540a4d4cf6d09d27c87ad067857a9c0c2eeb023ab7a56e058cd3113db4e9b1  /p/cells.lib
HASH
cp "$s"/{exp,log}.hex .
for stage in "$@"; do
case $stage in
verify)
iverilog -g2012 -s sram_tb -o sim $files "$s"/{fakeram45_512x64_behav,sram_tb}.sv 2> iverilog.log || { cat iverilog.log; exit 1; }
for trace in issue depth512; do vvp sim +path=$trace.txt; done | tee verify.log
iverilog -g2012 -s sram_stall_tb -o stall $files "$s"/{fakeram45_512x64_behav,sram_tb}.sv 2>> iverilog.log || { cat iverilog.log; exit 1; }
vvp stall | tee -a verify.log ;;
replay)
yosys -p 'read_liberty -ignore_miss_func -ignore_miss_dir /p/cells.lib; write_verilog -noattr cells.v' > models.log
python3 /work/src/lut.py
for phase in issue overlap; do
    ./replay -8 "$phase.txt" > "$phase.sim"
    mv normalized.vcd "$phase.vcd"
done ;;
map)
printf 'set_driving_cell BUF_X1\nset_load 5.0\n' > loads
yosys -p "
read_liberty -lib /p/cells.lib
read_liberty -lib /m/fakeram45_512x64.lib
read_verilog -sv -DMAP_ICG $files
hierarchy -check -top r2_tile_sram_top
proc; opt; check -assert
select -assert-none t:\$mul t:\$macc
synth -noabc
dfflibmap -liberty /p/cells.lib
abc -liberty /p/cells.lib -constr loads -D 1000
clean
flatten
clean
select -assert-count 16 t:fakeram45_512x64
select -assert-count 138 t:CLKGATE_X1
hilomap -hicell LOGIC1_X1 Z -locell LOGIC0_X1 Z
stat -liberty /p/cells.lib -liberty /m/fakeram45_512x64.lib
write_verilog -noattr mapped.v" > map.log
python3 -c 'import re;print(re.sub(r"^  (wire|output|input) signed ",r"  \1 ",open("mapped.v").read(),flags=re.M))' > structural.v ;;
*) STAGE=$stage openroad -no_init -threads 12 -exit "$s/sram_pnr.tcl" > "$stage.log" 2>&1 ;;
esac
done
