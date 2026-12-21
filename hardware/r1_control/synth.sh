#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
bad='t:$mul t:$macc t:$macc_v2 t:$div t:$mod t:$pow'
"${YOSYS:-yosys}" -q -p "read_verilog -sv hardware/r1_control/kv.sv hardware/r1_control/control.sv;
 hierarchy -check -top r1_control; proc; opt; select -assert-none $bad;
 synth_xilinx -family xcup -top r1_control -nolutram -noiopad -flatten;
 select -assert-none $bad t:DSP48E1 t:DSP48E2;
 check -assert; tee -q -o $tmp/stat.json stat -json"
python3 -c 'import json,sys;print(json.dumps(json.load(open(sys.argv[1]))["design"]["num_cells_by_type"],indent=2))' "$tmp/stat.json"
