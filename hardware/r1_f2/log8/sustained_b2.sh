#!/usr/bin/env bash
# Sustained autoregressive decode with the staged v2 executor and behavioral XPM.
#   reference OUT PORTS CONSTANTS DECISIONS WORD  B=1 replay of the prompt in ROM word WORD
#   dual      OUT PORTS CONSTANTS DECISIONS       B=2: ROM words 0 and 1 share every weight burst
#   atg       OUT PORTS CONSTANTS 2               B=2 behind the F2 memory boundary, with faults
set -euo pipefail
mode=${1:?reference or dual}
out=$(realpath -m "${2:?scratch}")
ports=$(realpath "${3:?Log8 ports}")
rom=$(realpath "${4:?constants.bin}")
decisions=${5:?decisions}
mkdir -p "$out"
export R1_VECTOR=1 R1_LOG8=1 R1_LOG8_V2=1 R1_BANKS=16 R1_PAGED=1 R1_SHARED=1 R1_SHORT=1 R1_BUFFERED=0
case $mode in
    reference) export R1_BATCH=1 ;;
    dual|atg) export R1_BATCH=2 ;;
    *) exit 2 ;;
esac
hardware/r1_system/build.sh "$out" f2-list >"$out/files"
cp hardware/r1_exec/r1_exec.sv "$out/engine.sv"
python3 -c 'import sys; from pathlib import Path; from hardware.r1_f2.direct_signoff import scratch; scratch(Path(sys.argv[1]))' "$out/engine.sv"
sed -i '/^hardware\/r1_exec\/r1_exec.sv$/d' "$out/files"
common=(-Wno-fatal --cc --build -j 3 -f "$out/files" "$out/engine.sv" -DR1_SCRATCH_L2
        hardware/r1_f2/scratch_candidate/{model,r1_scratch_candidate}.sv)
if [[ $mode == reference ]]; then
    word=${6:?prompt word}
    verilator "${common[@]}" --top-module r1_system --Mdir "$out/system" \
        -CFLAGS "-DR1_PROMPT_WORD=$word" --exe "$PWD/hardware/r1_system/sim.cpp"
    "$out/system/Vr1_system" "$ports" "$rom" "$out/out.bin" 1 "$decisions" | tee "$out/full.log"
elif [[ $mode == dual ]]; then
    verilator "${common[@]}" --top-module r1_dual --Mdir "$out/dual" \
        --exe "$PWD/hardware/r1_f2/log8/sim_b2.cpp"
    "$out/dual/Vr1_dual" "$ports" "$rom" "$out" "$decisions" | tee "$out/full.log"
else
    [[ $decisions == 2 ]] || { echo "the F2 core runs two decisions" >&2; exit 2; }
    verilator "${common[@]}" --top-module r1_f2_atg --Mdir "$out/atg" -DR1_HBM32 \
        -CFLAGS "-DR1_LOG8 -DR1_HBM32 -DR1_DIRECT32 -DR1_LOG8_V2 -DR1_BATCH2" \
        hardware/r1_f2/{bridge,atg,direct32}.sv --exe "$PWD/hardware/r1_f2/atg.cpp"
    run=("$out/atg/Vr1_f2_atg" "$ports" "$rom")
    { "${run[@]}" rom-error; "${run[@]}" weight-error; "${run[@]}"; } | tee "$out/atg.log"
fi
