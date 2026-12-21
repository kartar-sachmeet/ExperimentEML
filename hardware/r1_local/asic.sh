#!/usr/bin/env bash
set -euo pipefail
out=$(realpath -m "${1:?scratch directory}")
mkdir -p "$out"
lib="$out/cells.lib"
if [[ ! -f $lib ]]; then
  curl -fsSL https://raw.githubusercontent.com/The-OpenROAD-Project/OpenROAD-flow-scripts/master/flow/platforms/nangate45/lib/NangateOpenCellLibrary_typical.lib -o "$lib"
fi
echo "8d540a4d4cf6d09d27c87ad067857a9c0c2eeb023ab7a56e058cd3113db4e9b1  $lib" | sha256sum -c -
printf 'set_driving_cell BUF_X1\nset_load 5.0\n' >"$out/loads"
for mode in direct pipeline; do
flags=""
if [[ $mode == pipeline ]];then flags="-DPE_PIPE";fi
for top in int8 bf16 log8;do
  guard=""
  if [[ $top == log8 ]];then guard='select -assert-none t:$mul t:$macc;';fi
  yosys -p "read_verilog -sv $flags hardware/r1_local/pe.sv; hierarchy -top $top; proc; flatten; opt; $guard synth -top $top -noabc; dfflibmap -liberty $lib; abc -liberty $lib -constr $out/loads -D 1000; clean; stat -liberty $lib" >"$out/$mode-$top.log"
  grep -E 'ABC:.*Delay|Chip area|ABC:.*lev =' "$out/$mode-$top.log"|tail -3
done
done
python - "$out" <<'PY'
import json, re, sys
from pathlib import Path
out=Path(sys.argv[1])
report={}
for mode in ("direct","pipeline"):
    report[mode]={}
    for top in ("int8","bf16","log8"):
        data=(out/f"{mode}-{top}.log").read_text()
        area=float(re.findall(r"Chip area for module .*: ([0-9.]+)",data)[-1])
        delay=float(re.findall(r"Delay = +([0-9.]+) ps",data)[-1])
        report[mode][top]=dict(area_um2=area,delay_ps=delay)
Path("docs/research/r1_local/asic.json").write_text(json.dumps(report,indent=2)+"\n")
PY
