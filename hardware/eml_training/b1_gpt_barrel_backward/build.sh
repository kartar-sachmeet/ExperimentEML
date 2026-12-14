#!/usr/bin/env bash
set -eu
D=hardware/eml_training/b1_gpt_barrel_backward
Y=.venv/bin/yowasp-yosys
T=champion_bwd_top
V="$D/champion_bwd_cell.v $D/champion_adamw_unit.v $D/champion_bwd_top.v"
case "$1" in
 sim) $Y -p "read_verilog $V; chparam -set N_LANES 2 $T; hierarchy -top $T; proc; write_cxxrtl -noflatten $D/model.cc" >$D/sim.log 2>&1
 inc=$(.venv/bin/python -c 'import sysconfig; print(sysconfig.get_path("purelib"))')/yowasp_yosys/share/include/backends/cxxrtl/runtime
 g++ -std=c++17 -O1 -I"$inc" "$D/bench.cc" -o "$D/bench" ;;
 x) $Y -p "read_verilog $V; synth_xilinx -family xcup -uram -top $T; tee -o $D/xcup.json stat -json" >$D/xcup.log 2>&1 ;;
 e) $Y -p "read_verilog -DECP5 $V; synth_ecp5 -top $T -json $D/ecp5.json; tee -o $D/ecp5_stat.json stat -json" >$D/ecp5.log 2>&1
 .venv/bin/yowasp-nextpnr-ecp5 --85k --package CABGA381 --speed 6 --freq 60 --timing-allow-fail --lpf-allow-unconstrained --json $D/ecp5.json --report $D/route.json >$D/route.log 2>&1 ;;
esac
