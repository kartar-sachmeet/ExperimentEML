#!/usr/bin/env bash
# Use exactly the staged executor substitution, with behavioral XPM memory.
set -euo pipefail
out=$(realpath -m "${1:?scratch}")
ports=$(realpath "${2:?Log8 ports}")
rom=$(realpath "${3:?constants.bin}")
mkdir -p "$out"
export R1_VECTOR=1 R1_LOG8=1 R1_BANKS=16 R1_PAGED=1 R1_SHARED=1 R1_SHORT=1 R1_BUFFERED=0
hardware/r1_system/build.sh "$out" f2-list >"$out/files"
cp hardware/r1_exec/r1_exec.sv "$out/engine.sv"
python3 -c 'import sys; from pathlib import Path; from hardware.r1_f2.direct_signoff import scratch; scratch(Path(sys.argv[1]))' "$out/engine.sv"
sed -i '/^hardware\/r1_exec\/r1_exec.sv$/d' "$out/files"
common=(-Wno-fatal --cc --build -j 3 -f "$out/files" "$out/engine.sv"
        hardware/r1_f2/scratch_candidate/{model,r1_scratch_candidate}.sv)
if [[ ${R1_LOG8_V2:-0} == 1 ]]; then common+=(-DR1_SCRATCH_L2); fi
case ${4:-first} in
    first|system)
        verilator "${common[@]}" --top-module r1_system --Mdir "$out/system" --exe "$PWD/hardware/r1_system/sim.cpp"
        mode=()
        if [[ ${4:-first} == first ]]; then mode=(--first-layer); fi
        "$out/system/Vr1_system" "$ports" "$rom" "$out/out.bin" 1 2 "${mode[@]}" | tee "$out/full.log" ;;
    atg)
        flags="-DR1_LOG8 -DR1_HBM32 -DR1_DIRECT32"
        if [[ ${R1_LOG8_V2:-0} == 1 ]]; then flags+=" -DR1_LOG8_V2"; fi
        verilator "${common[@]}" --top-module r1_f2_atg --Mdir "$out/atg" -DR1_HBM32 \
            -CFLAGS "$flags" hardware/r1_f2/{bridge,atg,direct32}.sv \
            --exe "$PWD/hardware/r1_f2/atg.cpp"
        run=("$out/atg/Vr1_f2_atg" "$ports" "$rom")
        { "${run[@]}" rom-error; "${run[@]}" weight-error; "${run[@]}"; } | tee "$out/atg.log" ;;
    *) exit 2 ;;
esac
