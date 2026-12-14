#!/bin/bash
# Reproduce ARCH_CHAMPION_V2_TRAPFREE45 evidence. Run from the repository root
# (YoWASP tools mount only $PWD, so every path below is relative).
#   run45.sh model    tables + 1M accuracy sweep + fixture model (model45_report.json, expected.txt)
#   run45.sh sim      CXXRTL top (N_LANES=2) + cell-level random check
#   run45.sh synth    Yosys synth_xilinx -family xcup -uram (N=1, N=4) and synth_ecp5 (N=1)
set -eu
D=hardware/eml_fpga/champion_v2_trapfree45
Y=.venv/bin/yowasp-yosys
PY=.venv/bin/python
INC=.venv/lib/python3.13/site-packages/yowasp_yosys/share/include/backends/cxxrtl/runtime
SRC="read_verilog -noautowire $D/trapfree45_cell.v $D/trapfree45_top.v"
TOP=ARCH_CHAMPION_V2_TRAPFREE45
case "${1:-all}" in
 model)
  (cd $D && ../../../$PY model45.py tables && ../../../$PY model45.py accuracy 1000000 && ../../../$PY model45.py fixtures 2) ;;
 sim)
  $Y -q -p "$SRC; chparam -set N_LANES 2 $TOP; hierarchy -top $TOP; proc; flatten; write_cxxrtl $D/model45_cxxrtl.cc" > $D/cxxrtl_gen.log 2>&1
  g++ -O1 -std=c++17 -I $INC -I $D -o $D/bench45 $D/bench45.cc
  $D/bench45 $D/expected.txt > $D/cxxrtl_report.json
  $Y -q -p "read_verilog -noautowire $D/trapfree45_cell.v; hierarchy -top eml45_cell; proc; flatten; write_cxxrtl $D/cell45_cxxrtl.cc" >> $D/cxxrtl_gen.log 2>&1
  g++ -O1 -std=c++17 -I $INC -I $D -o $D/cellbench45 $D/cellbench45.cc
  (cd $D && ../../../$PY cellvec45.py 1000000)
  $D/cellbench45 $D/cellvec45.txt > $D/cell_cxxrtl_report.json ;;
 synth)
  for n in 1 4; do
   $Y -p "$SRC; chparam -set N_LANES $n $TOP; synth_xilinx -family xcup -uram -top $TOP; tee -o $D/synth_xcup_n$n.json stat -json" > $D/synth_xcup_n$n.log 2>&1 &
  done
  $Y -p "$SRC; chparam -set N_LANES 1 $TOP; hierarchy -top $TOP; setattr -unset ram_style */m:*; synth_ecp5 -top $TOP; tee -o $D/synth_ecp5_n1.json stat -json" > $D/synth_ecp5_n1.log 2>&1 &
  wait ;;
esac
