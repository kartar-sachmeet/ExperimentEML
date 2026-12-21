#!/usr/bin/env bash
# Run from the repo root. Only a local, pinned Nangate45 library is used.
set -euo pipefail
lib=$(realpath "${1:?path to cells.lib}")
mkdir -p "${2:?scratch directory}"
out=$(realpath "$2")
echo "8d540a4d4cf6d09d27c87ad067857a9c0c2eeb023ab7a56e058cd3113db4e9b1  $lib" | sha256sum -c -
printf 'set_driving_cell BUF_X1\nset_load 5.0\n' > "$out/loads"
yosys -V
names=(log8 int8 bf16 lse runtime)
for i in 0 1 2 3 4; do
    name=${names[i]}
    guard=""
    if [[ $i == 0 || $i == 3 ]]; then guard='select -assert-none t:$mul t:$macc;'; fi
    echo "$name"
    yosys -p "
        read_verilog -sv -DPE_PIPE hardware/r1_local/pe.sv hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v hardware/r1_tile/tile.sv
        chparam -set FORMAT $i r1_tile
        hierarchy -check -top r1_tile
        proc; flatten; opt; clean
        $guard
        synth -top r1_tile -noabc
        dfflibmap -liberty \"$lib\"
        abc -liberty \"$lib\" -constr \"$out/loads\" -D 1000
        clean
        stat -liberty \"$lib\"
        write_verilog -noattr \"$out/$name.v\"
    " > "$out/$name.log"
    grep -E 'ABC:.*Delay =|Chip area for module' "$out/$name.log"
done
