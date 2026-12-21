#!/usr/bin/env bash
set -euo pipefail
export PYTHONPATH=$PWD
src=$PWD/hardware/r1_chip
export LIB=$(realpath "$1/lib/sky130_fd_sc_hd__tt_025C_1v80.lib")
export ORIGINAL=$(realpath "$2")
mode=$3
mkdir "$4"
cd "$4"
yosys -Q -p "read_liberty -ignore_miss_func -ignore_miss_dir $LIB; write_verilog -noattr cells.v" > models.log
python3 -m hardware.r1_chip.replay --gates "$ORIGINAL/routed.v" cells.v --trace "$mode"
openroad -no_init -threads 2 -exit "$src/power.tcl" > power.log
head -6 coverage.rpt
tail -4 power.log
