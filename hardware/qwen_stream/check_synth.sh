#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
tmp=$(mktemp -d .synth.XXXXXX)
trap 'rm -rf "$tmp"' EXIT
bad='t:$mul t:$macc t:$macc_v2 t:$div t:$mod t:$divfloor t:$modfloor t:$pow'
"${YOSYS:-.venv/bin/yowasp-yosys}" -q -p "read_verilog -sv hardware/qwen_fixed/qf_pe.v hardware/qwen_stream/stream.sv;
 hierarchy -check -top stream; proc; opt; select -assert-none $bad;
 synth_xilinx -family xcup -top stream -noiopad; select -assert-none $bad t:DSP48E1 t:DSP48E2;
 tee -q -o $tmp/stat.json stat -json"
python3 -c 'import json,sys;print(json.dumps(json.load(open(sys.argv[1]))["design"]["num_cells_by_type"],indent=2))' "$tmp/stat.json"
