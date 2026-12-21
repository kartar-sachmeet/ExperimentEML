#!/usr/bin/env bash
# Standalone feasibility run, outside the shuttle harness. See R1_CHIP.md.
set -euo pipefail
src=$(realpath "$(dirname "$0")")
export SKY=$(realpath "${1:?ORFS sky130hd platform}")
out=$(realpath -m "${2:?fresh working directory}")
mode=${3:?1 for paired, 0 for Log8}
[[ $mode == 0 || $mode == 1 ]]
mkdir "$out"
cd "$out"
export LIB=$SKY/lib/sky130_fd_sc_hd__tt_025C_1v80.lib
sha256sum "$LIB" "$SKY"/lef/sky130_fd_sc_hd{.tlef,_merged.lef} "$SKY"/{global_connect,pdn,make_tracks,setRC}.tcl "$SKY"/rcx_patterns.rules "$src"/{sky.sh,sky.tcl,tt_um_r1_dot.sv} "$src"/../r1_local/pe.sv >inputs.sha256
top=tt_um_r1_dot
yosys -l synth.log -p "
 read_verilog -sv $src/../r1_local/pe.sv $src/$top.sv
 chparam -set WITH_INT8 $mode $top
 synth -top $top -flatten -noabc
 dfflibmap -liberty $LIB
 abc -liberty $LIB -dont_use sky130_fd_sc_hd__lpflow* -dont_use sky130_fd_sc_hd__probe*
 hilomap -hicell sky130_fd_sc_hd__conb_1 HI -locell sky130_fd_sc_hd__conb_1 LO
 splitnets
 clean
 stat -liberty $LIB
 write_verilog -noattr -noexpr -nodec mapped.v
" >synth.stdout
grep 'Chip area' synth.log
openroad -no_init -threads 3 -exit "$src/sky.tcl" >physical.log 2>&1 || { tail -15 physical.log; exit 1; }
grep -E 'Design area|worst slack|violations = |routed=|connected\.' physical.log |tail -10
sha256sum --quiet -c inputs.sha256
for f in drc.rpt limits.rpt; do test -f "$f" && test ! -s "$f" || exit 1; done
for f in route.odb route.def routed.v route.spef annotation.rpt timing.rpt; do test -s "$f"; done
grep -F 'Found 0 partially unannotated drivers.' annotation.rpt
grep -F 'Found 0 net violations.' physical.log
grep -F 'Found 0 pin violations.' physical.log
for net in VDD VSS; do grep -F "All shapes on net $net are connected." physical.log; done
if grep -E 'sky130_fd_sc_hd__(probe|lpflow)' routed.v; then exit 1; fi
grep -Fx 'routed=1' physical.log
awk '/^worst slack (min|max) / {if ($4 !~ /^[0-9]+[.][0-9]+$/) exit 1; seen[$3]++} END {if (!seen["min"] || !seen["max"]) exit 1}' physical.log
