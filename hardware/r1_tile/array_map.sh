#!/usr/bin/env bash
# Hierarchical synthesis from the repository root, no platform downloads.
set -euo pipefail
lib=$(realpath "${1:?local Nangate45 typical Liberty}")
out=$(realpath -m "${2:?scratch directory}")
# Keep the baseline default and separate the optional schedule's reports.
reload=""
case ${R1_EARLY_RELOAD:-0} in
    0) ;;
    1) out="$out/early"; reload="-set EARLY_RELOAD 1" ;;
    *) echo "Expected R1_EARLY_RELOAD=0 or 1" >&2; exit 2 ;;
esac
mkdir -p "$out"
export TMPDIR="$out" OMP_NUM_THREADS=1
echo "8d540a4d4cf6d09d27c87ad067857a9c0c2eeb023ab7a56e058cd3113db4e9b1  $lib" | sha256sum -c -
printf 'set_driving_cell BUF_X1\nset_load 5.0\n' > "$out/loads"
modes=(log8 int8 bf16)
if [[ -n ${3:-} && ! $3 =~ ^(log8|int8|bf16)-(direct|pipe)$ ]]; then
    echo "Invalid array mode $3" >&2
    exit 2
fi
for schedule in direct pipe; do
    flags=""
    if [[ $schedule == pipe ]]; then flags=-DPE_PIPE; fi
    for i in 0 1 2; do
        name=${modes[i]}-$schedule
        if [[ -n ${3:-} && $name != "$3" ]]; then continue; fi
        guard=""
        if [[ $i == 0 ]]; then guard='select -assert-none t:$mul t:$macc;'; fi
        yosys -p "
            read_verilog -sv $flags hardware/r1_local/pe.sv hardware/r1_tile/array.sv
            chparam -set FORMAT $i $reload r1_array
            hierarchy -check -top r1_array
            proc; opt; check -assert
            $guard
            synth -noabc
            dfflibmap -liberty \"$lib\"
            abc -liberty \"$lib\" -constr \"$out/loads\" -D 1000
            clean
            tee -o \"$out/$name.json\" stat -json -liberty \"$lib\"
            rename -top r1_array
            write_verilog -noattr \"$out/$name.v\"
            stat -liberty \"$lib\"
        " > "$out/$name.log"
        echo "$name"
        grep 'Chip area for' "$out/$name.log" |tail -1
    done
done
