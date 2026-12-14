#!/usr/bin/env bash
# run_b2.sh -- Track B2 (Claude) reproduction. Run from the repository root:
#   hardware/eml_training/b2_claude_hbm_streamer/run_b2.sh {sim|mutants|synth|model|all}
# YoWASP tools mount only $PWD, so every path below is relative to the repository root.
set -euo pipefail
D=hardware/eml_training/b2_claude_hbm_streamer
Y=.venv/bin/yowasp-yosys
PY=.venv/bin/python
INC=.venv/lib/python3.13/site-packages/yowasp_yosys/share/include/backends/cxxrtl/runtime
SRC="read_verilog -noautowire $D/eml_hbm2_pingpong_streamer.v $D/eml_b2_channel.v"
case "${1:-all}" in
 sim)
  $Y -q -p "$SRC; hierarchy -check -top eml_b2_channel; proc; flatten; write_cxxrtl $D/b2_cxxrtl.cc" > $D/cxxrtl_gen.log 2>&1
  g++ -O2 -std=c++17 -I $INC -I $D -o $D/bench_hbm2 $D/bench_hbm2_cxxrtl.cc
  $D/bench_hbm2 $D/cxxrtl_b2_report.json 2> $D/bench_hbm2.log ;;
 mutants)
  # Each mutant must be caught by the bench (checker sensitivity).
  M=$D/mutants; mkdir -p $M
  sed 's/b = (9.d1 << P4K) - {{(9-P4K){1.b0}}, line_beat};/b = 8'"'"'d128;/' $D/eml_hbm2_pingpong_streamer.v > $M/no4k.v
  sed 's/rw_wa <= {rh, roff};/rw_wa <= {rh, idoff[0]};/' $D/eml_hbm2_pingpong_streamer.v > $M/rid_ignored.v
  sed 's/fence_ok = !w_act \&\& (w_tile == r_tile) \&\& (aw_cnt == b_cnt);/fence_ok = 1'"'"'b1;/' $D/eml_hbm2_pingpong_streamer.v > $M/no_fence.v
  for m in no4k rid_ignored no_fence; do
    cmp -s $M/$m.v $D/eml_hbm2_pingpong_streamer.v && { echo "mutant $m not applied"; exit 1; }
    $Y -q -p "read_verilog -noautowire $M/$m.v $D/eml_b2_channel.v; hierarchy -top eml_b2_channel; proc; flatten; write_cxxrtl $M/b2_cxxrtl.cc" >> $M/gen.log 2>&1
    cp $D/bench_hbm2_cxxrtl.cc $M/bench.cc   # quoted #include resolves next to the source first
    g++ -O1 -std=c++17 -I $INC -I $M -o $M/bench_$m $M/bench.cc
    B2ONLY=jitter_stall50_len128_waits B2SKIPSWEEP=1 B2LIM=2000000 $M/bench_$m $M/report_$m.json 2> $M/$m.log || true
  done ;;
 synth)
  jobs=()
  $Y -p "$SRC; hierarchy -top eml_hbm2_pingpong_streamer; synth_xilinx -family xcup -uram -top eml_hbm2_pingpong_streamer; tee -o $D/synth_xcup_streamer.json stat -json" > $D/synth_xcup_streamer.log 2>&1 &
  jobs+=("$!")
  for n in 1 4; do
   $Y -p "$SRC; chparam -set N_CH $n eml_b2_array; hierarchy -top eml_b2_array; synth_xilinx -family xcup -uram -top eml_b2_array; tee -o $D/synth_xcup_array_n$n.json stat -json" > $D/synth_xcup_array_n$n.log 2>&1 &
   jobs+=("$!")
  done
  for job in "${jobs[@]}"; do wait "$job"; done ;;
 native)
  $Y -p "read_verilog -sv -DB2_NATIVE_URAM $D/eml_hbm2_pingpong_streamer.v $D/eml_b2_channel.v; synth_xilinx -family xcup -uram -flatten -top eml_b2_channel; select -assert-count 8 t:URAM288; select -assert-none t:DSP48E2; select -assert-count 8 t:URAM288 r:OREG_B=TRUE %i; tee -o $D/native_xcup.json stat -json" > "$D/native_xcup.log" 2>&1 ;;
 model)
  $PY $D/b2_roofline.py ;;
 all)
  "$0" sim; "$0" mutants; "$0" synth; "$0" model ;;
esac
