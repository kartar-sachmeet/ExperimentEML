#!/bin/bash
# Run at the repository root. All generated outputs stay within the champion directory.
set -euo pipefail
D=hardware/eml_fpga/ensemble_champion
V=$D/refined
C=hardware/eml_fpga/arch_claude_lns
N=hardware/eml_fpga/arch_neon_array
I=.venv/lib/python3.13/site-packages/yowasp_yosys/share/include/backends/cxxrtl/runtime
.venv/bin/python -B "$D/tables.py"
.venv/bin/python -B "$V/correction.py"
.venv/bin/python -B "$D/precision.py"
.venv/bin/python -B "$D/cancel.py"
.venv/bin/yowasp-yosys -p "read_verilog $N/eml_neon_simd_cluster.v; hierarchy -top eml_cell_mf; proc; write_cxxrtl $D/neon_cell.cc" > "$D/neon_cell.log" 2>&1
for name in jepa_dim4 transformer_s3 rtx_spheres5; do "$N/sim_driver" "$N/$name.prog.txt" > "$D/replay_$name.json"; done
g++ -O3 -std=c++17 -I"$I" "$D/clamp.cc" -o "$D/clamp"
"$D/clamp" "$N/rtx_spheres5.prog.txt" > "$D/clamp.json"
g++ -O3 -std=c++17 -I"$I" "$C/sim_main.cc" -o "$D/claude_sim"
"$D/claude_sim" "$C/prog_jepa_dim4.txt" "$C/prog_transformer_s3.txt" "$D/cancel.txt" > "$D/claude_replay.json"
bash "$V/build.sh" sim
g++ -O3 -std=c++17 -I"$I" "$V/bench.cc" -o "$V/bench"
"$V/bench" hardware/eml_fpga/arch_gpt_hybrid/vectors.txt > "$V/simulation.json"
bash "$D/check_board.sh" "$V" 16
for n in 1 4 8; do bash "$V/build.sh" m "$n"; bash "$V/build.sh" u "$n"; bash "$V/build.sh" x "$n"; done
for n in 1 4; do bash "$V/build.sh" e "$n"; done
for seed in 3 11; do
 .venv/bin/yowasp-nextpnr-ecp5 --85k --package CABGA381 --speed 6 --freq 100 --timing-allow-fail --seed "$seed" --lpf hardware/eml_fpga/arch_gpt_hybrid/ulx3s.lpf --json "$V/physical/e1.json" --textcfg "$V/physical/seed$seed.config" --report "$V/physical/seed$seed.json" > "$V/physical/seed$seed.log" 2>&1
done
bash "$D/pack.sh"
.venv/bin/python -B "$D/report.py"
