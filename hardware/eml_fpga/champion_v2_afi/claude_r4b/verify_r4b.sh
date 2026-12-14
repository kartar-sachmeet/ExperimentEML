#!/bin/bash
# Claude Stage 4B reproduction, run from the repository root.
# Rebuilds the CXXRTL model, GPT's bench, the stress bench (with the per-cycle
# registered-busy equivalence assertion) and the xcup / ECP5 builds.
set -euo pipefail
D=hardware/eml_fpga/champion_v2_afi
O=$D/claude_r4b
R=.venv/lib/python3.13/site-packages/yowasp_yosys/share/include/backends/cxxrtl/runtime
mkdir -p $O/bin
bash $D/build.sh sim
g++ -O3 -std=c++17 -I$R $D/bench.cc -o $D/bench
$D/bench $D/vectors.txt > $D/cxxrtl.json
g++ -O2 -DCHECK_BUSY -std=c++17 -I$D -I$R $O/stress_bench.cc -o $O/bin/stress_after
.venv/bin/python -B $O/stress.py $O/bin/stress_after after
for n in 2 4 16; do bash $D/build.sh x $n; done
bash $D/build.sh e 2
# F2 witnesses against Neon's unmodified model (read-only):
g++ -O1 -std=c++17 -I$R -Ihardware/eml_fpga/aws_f2_v2 $O/f2_witness/f2_witness.cc -o $O/bin/f2_witness
$O/bin/f2_witness > $O/f2_witness/f2_witness.json
