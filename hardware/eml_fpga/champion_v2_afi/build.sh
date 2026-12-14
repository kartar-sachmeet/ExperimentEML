#!/bin/bash
set -eu
D=hardware/eml_fpga/champion_v2_afi
T=ARCH_CHAMPION_V2_BINARY32_URAM
n=${2:-4}
Y=.venv/bin/yowasp-yosys
V="$D/champion_v2_cell.v $D/champion_v2_top.v"
case "$1" in
 sim) "$Y" -p "read_verilog -noautowire $V; hierarchy -top $T; proc; flatten; write_cxxrtl $D/model.cc" > "$D/model.log" 2>&1 ;;
 x) "$Y" -p "read_verilog -noautowire $V; chparam -set N_LANES $n $T; synth_xilinx -family xcup -uram -top $T; tee -o $D/x$n.json stat -json" > "$D/x$n.log" 2>&1 ;;
 e) "$Y" -p "read_verilog -noautowire -DECP5 $V; chparam -set N_LANES $n $T; synth_ecp5 -top $T -json $D/ecp5_n$n.json; tee -o $D/ecp5_stat_n$n.json stat -json" > "$D/ecp5_n$n.log" 2>&1
 .venv/bin/yowasp-nextpnr-ecp5 --85k --package CABGA381 --speed 6 --freq 100 --timing-allow-fail --lpf-allow-unconstrained --json "$D/ecp5_n$n.json" --report "$D/ecp5_route_n$n.json" > "$D/ecp5_route_n$n.log" 2>&1 ;;
esac
