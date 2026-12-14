#!/usr/bin/env bash
# Build and check the Claude B1+B2 integrated trainer. Run from the repository root (YoWASP mounts $PWD only).
set -eu
D=hardware/eml_training/integrated_b1_b2/claude
T=eml_hbm2_b1_b2_trainer_top
B1=hardware/eml_training/b1_gpt_barrel_backward/champion_bwd_cell.v      # GPT leaf modules, unmodified
B2=hardware/eml_training/b2_claude_hbm_streamer/eml_hbm2_pingpong_streamer.v   # audited streamer, unmodified
V="$B1 $D/b1i_arith.v $D/b1i_engine.v $B2 $D/$T.v"
Y=.venv/bin/yowasp-yosys
case "${1:-all}" in
lint)  $Y -q -p "read_verilog $V; hierarchy -check -top $T; proc; select -assert-none t:\$mul t:\$div t:\$mod t:\$pow" ;;
equiv) # b1i_add_align + b1i_add_round == b1_add for all 2^64 operand pairs (SAT over a flattened miter)
       $Y -p "read_verilog $B1 $D/b1i_arith.v $D/equiv_miter.v; hierarchy -top b1i_add_miter; proc; flatten; opt;
              sat -verify -prove same 1 -show-inputs b1i_add_miter" > $D/equiv.log 2>&1 && echo "equiv PROVED" ;;
sim)   $Y -q -p "read_verilog $V; hierarchy -top $T; proc; select -assert-none t:\$mul; write_cxxrtl -noflatten $D/model.cc" ;;
bench) inc=$(.venv/bin/python -c 'import sysconfig;print(sysconfig.get_path("purelib"))')/yowasp_yosys/share/include/backends/cxxrtl/runtime
       g++ -std=c++17 -O2 -I"$inc" -I$D $D/bench.cc -o $D/bench ;;
ref)   .venv/bin/python $D/ref_c.py ;;
run)   (cd $D && ./bench) ;;
synth) $Y -p "read_verilog $V; hierarchy -top $T; proc; select -assert-none t:\$mul; synth_xilinx -family xcup -uram -flatten -top $T; select -assert-none t:DSP48E2; tee -o $D/synth_xcup.json stat -json" > $D/synth_xcup.log 2>&1 ;;
all)   $0 lint; $0 equiv; $0 ref; $0 sim; $0 bench; $0 run ;;
esac
