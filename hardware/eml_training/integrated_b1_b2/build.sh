#!/usr/bin/env bash
set -eu
D=hardware/eml_training/integrated_b1_b2
O=${2:-$D}
mkdir -p "$O"
T=eml_hbm2_b1_b2_trainer_top
V="$D/champion_bwd_cell.v hardware/eml_training/b1_gpt_barrel_backward/champion_adamw_unit.v $D/eml_hbm2_pingpong_streamer.v $D/$T.v"
case "$1" in
sim) .venv/bin/yowasp-yosys -Q -T -q -p "read_verilog $V; hierarchy -top $T; proc; opt; select -assert-none t:\$mul; write_cxxrtl -noflatten" >"$O/model.cc" 2>"$O/sim.log" ;;
synth) .venv/bin/yowasp-yosys -p "read_verilog $V; hierarchy -top $T; proc; select -assert-none t:\$mul; scratchpad -set abc9.script +&if; scratchpad -set abc9.verify 0; synth_xilinx -family xcup -uram -flatten -top $T; select -assert-none t:DSP48E2; tee -o $D/xcup.json stat -json" >"$D/xcup.log" 2>&1 ;;
bench) inc=$(.venv/bin/python -c 'import sysconfig;print(sysconfig.get_path("purelib"))')/yowasp_yosys/share/include/backends/cxxrtl/runtime
# Quoted includes search the source directory first. Never pick up a stale model.
if [[ ! "$D" -ef "$O" ]]; then cp "$D/bench.cc" "$O/bench.cc"; fi
g++ -std=c++17 -O1 -I"$inc" "$O/bench.cc" -o "$O/bench";;
*) echo "unknown build stage: $1" >&2; exit 2;;
esac
