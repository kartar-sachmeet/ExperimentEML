#!/bin/bash
set -euo pipefail
D=hardware/eml_fpga/champion_v2_afi
bash "$D/build.sh" sim
.venv/bin/python -B "$D/vectors.py" > "$D/reference_final.log"
g++ -O3 -std=c++17 -I.venv/lib/python3.13/site-packages/yowasp_yosys/share/include/backends/cxxrtl/runtime "$D/bench.cc" -o "$D/bench"
"$D/bench" "$D/vectors.txt" > "$D/cxxrtl.json"
for n in 2 4 16; do bash "$D/build.sh" x "$n"; done
bash "$D/build.sh" e 2
.venv/bin/python -B "$D/report.py"
