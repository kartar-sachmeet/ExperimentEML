#!/usr/bin/env bash
# Run from the repository root. All generated files go into the probe directory.
set -eu
p=hardware/eml_fpga/gpt_r4b_probes
c=hardware/eml_fpga/champion_v2_trapfree45
yosys=.venv/bin/yowasp-yosys
inc=$(.venv/bin/python -c 'import sysconfig; print(sysconfig.get_path("purelib"))')/yowasp_yosys/share/include/backends/cxxrtl/runtime
src="read_verilog -noautowire $c/trapfree45_cell.v $c/trapfree45_top.v"
top=ARCH_CHAMPION_V2_TRAPFREE45
"$yosys" -Qq -p "$src; hierarchy -top $top; proc; flatten; write_cxxrtl $p/model45_cxxrtl.cc"
"$yosys" -Qq -p "$src; hierarchy -top eml45_cell; proc; flatten; write_cxxrtl $p/cell.cc"
for bench in cell_probe wrap; do
    g++ -std=c++17 -O1 -I"$inc" "$p/$bench.cc" -o "$p/$bench"
done
.venv/bin/python "$p/cell_probe.py"
"$p/wrap" > "$p/wrap.json"
for lanes in 1 4; do
    "$yosys" -Qq -p "$src; chparam -set N_LANES $lanes $top; synth_xilinx -family xcup -uram -top $top; tee -o $p/synth$lanes.json stat -json"
done
