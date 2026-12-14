#!/bin/bash
set -eu
D=hardware/eml_fpga/ensemble_champion
V=${1:-$D}
n=${2:-14}
.venv/bin/yowasp-yosys -p "read_verilog -noautowire $V/cell.v $V/top.v; hierarchy -top board; proc; flatten; write_cxxrtl $V/board_model.cc" > "$V/board_model.log" 2>&1
# Search the selected build before the main directory for its generated model.
g++ -O3 -std=c++17 -I"$V" -I.venv/lib/python3.13/site-packages/yowasp_yosys/share/include/backends/cxxrtl/runtime -x c++ -o "$V/board_test" - < "$D/board_test.cc"
"$V/board_test" "$n" > "$V/board_check.txt"
