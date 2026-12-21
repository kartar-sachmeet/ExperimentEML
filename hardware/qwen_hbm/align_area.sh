#!/usr/bin/env bash
# Compare standalone 33-bit aligners with identical port widths.
set -euo pipefail
cd "$(dirname "$0")/../.."
out=$(realpath -m "${1:?output directory}")
mkdir -p "$out"
for top in qf_mshift tile_align; do
  params=''
  if [[ $top == qf_mshift ]]; then params='-G W=33 -G KW=16'; fi
  "${YOSYS:-yosys}" -q -p "read_slang -j 1 --top $top $params -DQWEN_FAST hardware/qwen_fixed/qf_pe.v hardware/qwen_hbm/tile_bank.sv;
    hierarchy -check -top $top; proc; opt; select -assert-none t:\$mul t:\$macc;
    synth_xilinx -family xcup -top $top -noiopad -flatten;
    select -assert-none t:DSP48E1 t:DSP48E2;
    tee -q -o \"$out/$top.json\" stat -json"
done
