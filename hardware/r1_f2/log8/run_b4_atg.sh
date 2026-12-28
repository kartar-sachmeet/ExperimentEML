#!/usr/bin/env bash
# Run full top-level B=4 (R1_BATCH4) Verilator ATG simulation (signature 0x4c384434),
# optionally enabling R1_ROM_ROPE_CACHE (32-line / 2 KiB RoPE cache in r1_f2_rom).
# Usage:
#   hardware/r1_f2/log8/run_b4_atg.sh OUT PORTS CONSTANTS [baseline|rope_cache]
# Optional env:
#   R1_ATG_DDR_LATENCY=37  inject fixed DDR4 read round-trip latency cycles
#   JOBS=8                 parallel C++ compile jobs
set -euo pipefail
out=$(realpath -m "${1:?scratch dir}")
ports=$(realpath "${2:?Log8 32-port directory}")
rom=$(realpath "${3:?constants.bin}")
variant=${4:-baseline}
jobs=${JOBS:-8}
mkdir -p "$out"

export R1_VECTOR=1 R1_LOG8=1 R1_LOG8_V2=1 R1_BANKS=16 R1_PAGED=1 R1_SHARED=1 R1_SHORT=1 R1_BUFFERED=0 R1_BATCH=4
hardware/r1_system/build.sh "$out" f2-list >"$out/files"
cp hardware/r1_exec/r1_exec.sv "$out/engine.sv"
python3 -c 'import sys; from pathlib import Path; from hardware.r1_f2.direct_signoff import scratch; scratch(Path(sys.argv[1]))' "$out/engine.sv"
sed -i '/^hardware\/r1_exec\/r1_exec.sv$/d' "$out/files"

sv_extra=()
c_extra=()
case $variant in
    baseline) ;;
    rope_cache)
        sv_extra+=(-DR1_ROM_ROPE_CACHE)
        c_extra+=(-DR1_ROM_ROPE_CACHE)
        ;;
    *) echo "variant must be baseline or rope_cache" >&2; exit 2 ;;
esac

mdir="$out/atg_b4_${variant}"
verilator -Wno-fatal --cc -f "$out/files" "$out/engine.sv" -DR1_SCRATCH_L2 -DR1_HBM32 "${sv_extra[@]}" \
    hardware/r1_f2/scratch_candidate/{model,r1_scratch_candidate}.sv \
    hardware/r1_f2/{bridge,atg,direct32}.sv --top-module r1_f2_atg --Mdir "$mdir" \
    -CFLAGS "-O3 -march=native -DR1_LOG8 -DR1_HBM32 -DR1_DIRECT32 -DR1_LOG8_V2 -DR1_BATCH2 -DR1_BATCH4 ${c_extra[*]}" \
    --exe "$PWD/hardware/r1_f2/atg.cpp"
make -j"$jobs" -s OPT_FAST="-O3 -march=native" -C "$mdir" -f Vr1_f2_atg.mk Vr1_f2_atg

run=("$mdir/Vr1_f2_atg" "$ports" "$rom")
{ "${run[@]}" rom-error; "${run[@]}" weight-error; "${run[@]}"; } | tee "$out/atg_b4_${variant}.log"
