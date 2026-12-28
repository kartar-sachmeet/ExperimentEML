#!/usr/bin/env bash
set -euo pipefail
export QWEN_TILE=1 QWEN_QUEUE=1 QWEN_FAST=1 QWEN_R1=1
source hardware/qwen_hbm/files.sh
prepare=""
top=hbm_bank
options="-G GROUPS=1 -DR1_DIRECT32"
case $1 in
  log8) sources+=(-DR1_LOG8 hardware/r1_local/pe.sv hardware/r1_f2/log8/core.sv) ;;
  k2|b2|b4) sources+=(-DR1_LOG8 -DR1_LOG8_K2 hardware/r1_local/pe.sv hardware/r1_f2/log8/core.sv)
         if [[ $1 != k2 ]]; then
             sources+=(-DR1_LOG8_BATCH)
             options+=" -G BATCH=${1#b}"
             # Lower independent shifters before the quadratic SAT sharing pass.
             prepare='proc; opt; techmap t:$shr;'
         fi ;;
  vector) top=r1_log8_vector; options=""; sources=(hardware/qwen_fixed/qf_pe.v hardware/qwen_stream/stream.sv hardware/r1_f2/log8/vector.sv) ;;
  direct32) ;;
  *) exit 2 ;;
esac
yosys -m slang -p "read_slang --top $top $options ${sources[*]}; $prepare synth_xilinx -family xcup -flatten -noiopad -top $top; check -assert; select -assert-none t:DSP48*; tee -o $2 stat -json"
