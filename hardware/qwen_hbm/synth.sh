#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
source hardware/qwen_hbm/files.sh
flags=()
if [[ ${QF_CSA:-0} == 1 ]]; then flags=(-DQF_CSA); fi
tmp=$(mktemp -d .hbmsynth.XXXXXX)
trap 'rm -rf "$tmp"' EXIT
bad='t:$mul t:$macc t:$macc_v2 t:$div t:$mod t:$divfloor t:$modfloor t:$pow'
.venv/bin/yowasp-yosys -q -p "read_slang -j 1 ${flags[*]} --top hbm_bank ${sources[*]};
 hierarchy -check -top hbm_bank; proc; opt; select -assert-none $bad;
 synth_xilinx -family xcup -top hbm_bank -noiopad -flatten; select -assert-none $bad t:DSP48E1 t:DSP48E2;
 tee -q -o $tmp/stat.json stat -json"
python3 -c 'import json,sys;print(json.dumps(json.load(open(sys.argv[1]))["design"]["num_cells_by_type"],indent=2))' "$tmp/stat.json"
