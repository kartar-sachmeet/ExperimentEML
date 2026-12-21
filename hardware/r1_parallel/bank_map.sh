#!/usr/bin/env bash
# Estimate a single Direct32 bank. ROM paths are relative to the repository.
set -euo pipefail
cd "$(dirname "$0")/../.."
out=$(realpath -m "${1:?output directory}")
mkdir -p "$out"
export TMPDIR="$out"
unset QWEN_MAC QWEN_WIDE
export QWEN_TILE=1 QWEN_QUEUE=1 QWEN_FAST=1 QWEN_R1=1
source hardware/qwen_hbm/files.sh
# Optional archived bank for before/after measurements with the same dependencies.
if [[ -n ${2:-} ]]; then
    [[ ${sources[3]} == hardware/qwen_hbm/hbm_bank.sv ]]
    sources[3]=$(realpath "$2")
fi
yosys -p "read_slang -j 1 --top hbm_bank -G GROUPS=1 -DR1_DIRECT32 ${sources[*]}
    hierarchy -check -top hbm_bank
    proc; opt; check -assert
    memory_collect; opt; stat; ltp -noff
    synth_xilinx -family xcup -top hbm_bank -noiopad
    check -assert
    select -assert-none t:DSP48E1 t:DSP48E2
    tee -q -o \"$out/area.json\" stat -json" > "$out/map.log" 2>&1
grep -E 'Longest topological path|Estimated number of LCs' "$out/map.log"
