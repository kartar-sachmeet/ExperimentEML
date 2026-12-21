#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/../.."
d=$(mktemp -d .equivalence.XXXXXX)
trap 'rm -rf "$d"' EXIT
src=hardware/eml_training/fused_lse_unit
cp "$src/test_fused_lse_cxxrtl.cc" "$d/"
.venv/bin/yowasp-yosys -q -p "read_verilog -sv $src/eml_fused_signed4_lane.v; hierarchy -check -top eml_fused_signed4_lane; proc; flatten; write_cxxrtl $d/fused_lse_cxxrtl.cc"
g++ -std=c++17 -O1 -I "$d" -I .venv/lib/python*/site-packages/yowasp_yosys/share/include/backends/cxxrtl/runtime experiments/eml_lm_scaling/equivalence_lane.cc -o "$d/lane"
if [ "$#" -eq 0 ]; then
    "$d/lane"
else
    "$@" "$d/lane"
fi
