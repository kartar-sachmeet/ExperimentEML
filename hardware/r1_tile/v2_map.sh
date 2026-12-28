#!/usr/bin/env bash
set -euo pipefail
cd /repo
for mode in log8 int8 bf16; do
    bash hardware/r1_tile/array_map.sh /work/cells.lib /work "$mode-direct"
done
yosys -p '
    read_verilog -sv hardware/r1_tile/pe_v2.sv hardware/r1_tile/array_v2.sv
    hierarchy -check -top r1_array_v2
    proc; opt; check -assert
    select -assert-none t:$mul t:$macc
    synth -noabc
    dfflibmap -liberty /work/cells.lib
    abc -liberty /work/cells.lib -constr /work/loads -D 1000
    clean
    tee -o /work/v2-direct.json stat -json -liberty /work/cells.lib
    rename -top r1_array
    write_verilog -noattr /work/v2-direct.v
    stat -liberty /work/cells.lib
' > /work/v2-direct.log
