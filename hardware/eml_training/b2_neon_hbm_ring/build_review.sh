#!/bin/bash
set -eu
D=hardware/eml_training/b2_neon_hbm_ring
S="read_verilog -noautowire $D/shift_adam_lane.v $D/eml_hbm2_axi_dma.v $D/eml_hbm2_slr_ring_top.v"
T=eml_hbm2_slr_ring_top
case "$1" in
sim) .venv/bin/yowasp-yosys -Qq -p "$S; hierarchy -top $T; proc; flatten; write_cxxrtl $D/hbm_ring_cxxrtl.cc";;
synth) .venv/bin/yowasp-yosys -Qq -p "$S; synth_xilinx -family xcup -uram -top $T; tee -o $D/hbm_ring_xcup_stat.json stat -json";;
esac
