#!/bin/bash
# Run from the repository root (YoWASP mounts $PWD; all paths relative).
set -eu
D=hardware/eml_training/b1_claude_lns_backward
Y=.venv/bin/yowasp-yosys
R=.venv/lib/python3.13/site-packages/yowasp_yosys/share/include/backends/cxxrtl/runtime
V="$D/lns_prims.v $D/lns_cmul.v $D/eml_bwd_lns_core.v $D/eml_shift_adamw.v $D/eml_lns_train_top.v"
T=eml_lns_train_top
case "$1" in
 gen) .venv/bin/python $D/gen_rtl.py ;;
 sim) "$Y" -p "read_verilog -noautowire $V; hierarchy -top $T; proc; flatten; write_cxxrtl $D/model.cc" > "$D/model.log" 2>&1
      g++ -O2 -std=c++17 -I$R -I$D $D/train_bench.cc -o $D/train_bench ;;
 prim) "$Y" -q -p "read_verilog -noautowire $D/lns_prims.v $D/lns_cmul.v $D/prim_test/prim_top.v; hierarchy -top prim_top; proc; flatten; write_cxxrtl $D/prim_test/prim_model.cc"
      g++ -O2 -std=c++17 -I$R $D/prim_test/prim_bench.cc -o $D/prim_test/prim_bench
      .venv/bin/python $D/prim_test/check_prims.py ;;
 x) n=${2:-1}; "$Y" -p "read_verilog -noautowire $V; chparam -set LOG2NL $n $T; synth_xilinx -family xcup -uram -flatten -top $T; tee -o $D/synth/xcup_l$n.json stat -json" > "$D/synth/xcup_l$n.log" 2>&1 ;;
 e) "$Y" -p "read_verilog -noautowire -DECP5 $V; chparam -set LOG2NL 0 -set NTB 2 $T; synth_ecp5 -noabc9 -top $T -json $D/synth/ecp5.json; tee -o $D/synth/ecp5_stat.json stat -json" > "$D/synth/ecp5.log" 2>&1
    .venv/bin/yowasp-nextpnr-ecp5 --85k --package CABGA381 --speed 6 --freq 100 --timing-allow-fail --lpf-allow-unconstrained --json "$D/synth/ecp5.json" --report "$D/synth/ecp5_route.json" > "$D/synth/ecp5_route.log" 2>&1 ;;
esac
