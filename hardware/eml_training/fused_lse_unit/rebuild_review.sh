#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/../../.."
D=hardware/eml_training/fused_lse_unit
top=eml_fused_signed4_lane
src="read_verilog -sv $D/$top.v"
Y=.venv/bin/yowasp-yosys
case "${1:-}" in
  xcup) "$Y" -q -p "$src; synth_xilinx -family xcup -top $top; tee -o $D/fused_lse_xcup_stat.json stat -json";;
  route) "$Y" -q -p "$src; synth_ecp5 -top $top -json $D/fused_lse_ecp5.json; tee -o $D/fused_lse_ecp5_stat.json stat -json"
    .venv/bin/yowasp-nextpnr-ecp5 --85k --package CABGA381 --speed 6 --freq 100 --timing-allow-fail --lpf-allow-unconstrained --json "$D/fused_lse_ecp5.json" --report "$D/fused_lse_ecp5_route.json" > "$D/fused_lse_route.log" 2>&1;;
  sim) "$Y" -q -p "$src; hierarchy -check -top $top; proc; flatten; write_cxxrtl $D/fused_lse_cxxrtl.cc"
    inc=(.venv/lib/python*/site-packages/yowasp_yosys/share/include/backends/cxxrtl/runtime)
    for exe in cross_lse test_fused_lse_cxxrtl; do
      g++ -std=c++17 -O1 -I "${inc[0]}" "$D/$exe.cc" -o "$D/$exe"
    done
    "$D/cross_lse" > "$D/cross_after.txt"
    "$D/test_fused_lse_cxxrtl";;
  *) echo "usage: $0 {sim|xcup|route}" >&2; exit 2;;
esac
