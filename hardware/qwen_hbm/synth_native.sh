#!/usr/bin/env bash
# Run the same checks using a native Yosys with read_slang (tested 0.69).
set -euo pipefail
cd "$(dirname "$0")/../.."
source hardware/qwen_hbm/files.sh
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
bad='t:$mul t:$macc t:$macc_v2 t:$div t:$mod t:$divfloor t:$modfloor t:$pow'
pre="select -assert-none $bad"
post="select -assert-none $bad t:DSP48E1 t:DSP48E2"
if [[ ${QWEN_MAC:-0} == 1 ]]; then
  pre='select -assert-count 32 t:$mul'
  post="select -assert-none $bad; select -assert-count 32 t:DSP48E2"
fi
"${YOSYS:-yosys}" -q -p "read_slang -j 1 --top hbm_bank ${sources[*]};
 hierarchy -check -top hbm_bank; proc; opt; $pre;
 synth_xilinx -family xcup -top hbm_bank -noiopad -flatten; $post;
 tee -q -o $tmp/stat.json stat -json"
python3 -c 'import json,sys;print(json.dumps(json.load(open(sys.argv[1]))["design"]["num_cells_by_type"],indent=2))' "$tmp/stat.json"
