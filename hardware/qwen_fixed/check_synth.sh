#!/usr/bin/env bash
# 1. Premap: after elaboration (proc/opt/wreduce/peepopt), no $mul/$pow/$div/$mod cells.
# 2. XCUP: synth_xilinx -family xcup maps zero DSP48E2. Prints the cell summary.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
Y="$here/../../.venv/bin/yowasp-yosys"
work=$(mktemp -d "${TMPDIR:-/tmp}/qwen_fixed_synth.XXXXXX")
trap 'rm -rf "$work"' EXIT
cp "$here"/qf_pe.v "$here"/exp.hex "$here"/log.hex "$work/"
cd "$work"
bad='t:$mul t:$pow t:$div t:$mod t:$divfloor t:$modfloor t:$macc t:$macc_v2'
"$Y" -q -p "read_verilog qf_pe.v; hierarchy -check -top qf_pe; proc; flatten; opt; wreduce; peepopt; opt_clean; \
    tee -o premap.txt select -count $bad; select -assert-none $bad"
echo "premap: $(tail -1 premap.txt | tr -s ' ')  -> PASS (no multiply/divide/power cells)"
"$Y" -q -p "read_verilog qf_pe.v; synth_xilinx -family xcup -flatten -top qf_pe; tee -q -o stat.json stat -json; \
    select -assert-none t:DSP48E2 t:DSP48E1 t:\$mul t:\$macc t:\$macc_v2"
"$here/../../.venv/bin/python" - <<'PY'
import json
cells = json.load(open("stat.json"))["design"]["num_cells_by_type"]
dsp = sum(v for k, v in cells.items() if "DSP" in k)
luts = sum(v for k, v in cells.items() if k.startswith("LUT"))
ffs = sum(v for k, v in cells.items() if k.startswith("FD"))
bram = {k: v for k, v in cells.items() if k.startswith("RAMB")}
print(f"xcup: DSP={dsp} LUT={luts} FF={ffs} CARRY={sum(v for k, v in cells.items() if k.startswith('CARRY'))} BRAM={bram} -> {'PASS' if dsp == 0 else 'FAIL'}")
raise SystemExit(dsp != 0)
PY
