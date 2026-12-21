#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
source hardware/r1_exec/files.sh
bad='t:$mul t:$macc t:$macc_v2 t:$div t:$mod t:$divfloor t:$modfloor t:$pow t:DSP48E1 t:DSP48E2'
"${YOSYS:-yosys}" -p "read_slang -j 1 --top r1_exec ${sources[*]};
    hierarchy -check -top r1_exec; proc; opt; check -assert;
    select -assert-none $bad; stat"
