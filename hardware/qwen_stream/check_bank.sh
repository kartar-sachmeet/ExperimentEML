#!/usr/bin/env bash
# Synthesize the exact same array as the Verilator sweep, without pad cells.
set -euo pipefail
cd "$(dirname "$0")/../.."
n=${1:-1}
w=${2:-14}
case "$n" in 1|4|16|32|64|128) ;; *) exit 2 ;; esac
case "$w" in 14|34) ;; *) exit 2 ;; esac
tmp=$(mktemp -d .synth.XXXXXX)
trap 'rm -rf "$tmp"' EXIT
bad='t:$mul t:$macc t:$macc_v2 t:$div t:$mod t:$divfloor t:$modfloor t:$pow'
.venv/bin/yowasp-yosys -q -p "read_slang -j 1 --top bank -G N=$n -G W=$w hardware/qwen_fixed/qf_pe.v hardware/qwen_stream/bank.sv;
 hierarchy -check -top bank; proc; opt; select -assert-none $bad;
 synth_xilinx -family xcup -top bank -noiopad -flatten; select -assert-none $bad t:DSP48E1 t:DSP48E2;
 tee -q -o $tmp/stat.json stat -json"
python3 -c 'import json,sys;print(json.dumps(json.load(open(sys.argv[1]))["design"]["num_cells_by_type"],indent=2))' "$tmp/stat.json"
