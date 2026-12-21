#!/bin/bash
set -eo pipefail
here=$(cd "$(dirname "$0")" && pwd)
mkdir -p "${1:?scratch directory}"
cd "$1"
sed '/^module r1_shell/,$d' "$here/crossing.sv" > channel.sv
xvlog -sv channel.sv "$here/test_crossing.sv"
xvlog "$XILINX_VIVADO/data/verilog/src/glbl.v"
xelab -L xpm -L unisims_ver --timescale 1ns/1ps test_crossing glbl -s cross_test
xsim cross_test -R >result.log
grep -F 'PASS 7 streams of 2048 transfers' result.log
! grep -E '^(Fatal|ERROR|Error):' result.log
