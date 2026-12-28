#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
out=$(realpath -m "${1:?build directory}")
mkdir -p "$out"
unset QWEN_MAC QWEN_WIDE
export QWEN_TILE=1 QWEN_QUEUE=1 QWEN_FAST=1 QWEN_R1=1
source hardware/qwen_hbm/files.sh
sources+=(-DR1_EXTERNAL hardware/qwen_stream/stream.sv hardware/r1_external/kv.sv hardware/r1_control/control.sv hardware/r1_exec/r1_exec.sv hardware/r1_system/system.sv)
if [[ ${R1_PAGED:-0} == 1 ]]; then sources+=(-DR1_PAGED hardware/r1_system/history.sv); fi
if [[ ${R1_VECTOR:-0} == 1 ]]; then
    sources+=(-DR1_VECTOR hardware/r1_parallel/swiglu.sv)
fi
if [[ ${R1_SHORT:-0} == 1 ]]; then sources+=(-DR1_SHORT); fi
case ${R1_BANKS:-1} in
    1) ;;
    2|4) sources+=("-DR1_BANKS=$R1_BANKS" -DR1_PARALLEL hardware/r1_parallel/bank.sv) ;;
    16) sources+=(-DR1_BANKS=16 -DR1_PARALLEL -DR1_DIRECT32 hardware/r1_parallel/bank.sv) ;;
    *) echo "R1_BANKS must be 1, 2, 4 or 16" >&2; exit 2 ;;
esac
if [[ ${R1_LOG8:-0} == 1 ]]; then
    [[ ${R1_BANKS:-1} == 16 && ${R1_VECTOR:-0} == 1 ]] || {
        echo 'Log8 requires 16 Direct32 banks and vector preload' >&2; exit 2; }
    sources+=(-DR1_LOG8 hardware/r1_local/pe.sv hardware/r1_f2/log8/core.sv)
fi
if [[ ${R1_LOG8_V2:-0} == 1 ]]; then
    [[ ${R1_LOG8:-0} == 1 ]] || { echo "v2 requires Log8" >&2; exit 2; }
    sources+=(-DR1_LOG8_K2 -DR1_LOG8_V2 hardware/r1_f2/log8/vector.sv)
fi
case ${R1_BATCH:-1} in
    1) ;;
    2) [[ ${R1_LOG8_V2:-0} == 1 ]] || { echo "B=2 requires Log8 v2" >&2; exit 2; }
       sources+=(-DR1_BATCH2 -DR1_LOG8_BATCH hardware/r1_system/dual.sv) ;;
    4) [[ ${R1_LOG8_V2:-0} == 1 ]] || { echo "B=4 requires Log8 v2" >&2; exit 2; }
       sources+=(-DR1_BATCH2 -DR1_BATCH4 -DR1_LOG8_BATCH hardware/r1_system/quad.sv) ;;
    *) echo "R1_BATCH must be 1, 2, or 4" >&2; exit 2 ;;
esac
if [[ ${R1_SHARED:-0} == 1 ]]; then
    [[ ${R1_PAGED:-0} == 1 ]] || { echo "shared attention needs paged mode" >&2; exit 2; }
    sources+=(-DR1_SHARED hardware/r1_attention/shared.sv)
fi
if [[ ${2:-} == f2-check || ${2:-} == f2-list || ${2:-} == f2-build ]]; then
    [[ ${R1_PAGED:-0}:${R1_SHARED:-0} == 1:1 ]] || exit 2
    if [[ ${R1_BANKS:-1} == 16 ]]; then
        [[ $2 == f2-list && ${R1_BUFFERED:-0} == 0 ]] || exit 2
    else
        [[ ${R1_BANKS:-1} == 2 ]] || exit 2
    fi
    if [[ ${R1_BUFFERED:-0} == 1 ]]; then sources+=(-DR1_BUFFERED); fi
    sources+=(hardware/r1_f2/rom.sv hardware/r1_f2/smoke.sv)
    if [[ $2 == f2-list ]]; then
        printf '%s\n' "${sources[@]}"
        exit
    fi
    if [[ $2 == f2-build ]]; then
        verilator -Wno-fatal --cc --build -j 3 --top-module r1_f2_smoke --Mdir "$out/smoke" \
          -CFLAGS "-O3 -march=native" "${sources[@]}" --exe "$PWD/hardware/r1_f2/replay.cpp"
        exit
    fi
    verilator --lint-only -Wno-fatal --top-module r1_f2_smoke "${sources[@]}"
    "${YOSYS:-yosys}" -p "read_slang -j 1 --top r1_f2_smoke ${sources[*]}; hierarchy -check -top r1_f2_smoke; proc; opt; check -assert; select -assert-none t:\$mul t:\$macc t:\$div t:\$mod t:\$pow; stat"
    exit
fi
if [[ ${2:-} == synth || ${2:-} == map ]]; then
    extra=""
    if [[ $2 == map ]]; then
        extra="synth_xilinx -family xcup -top r1_system -flatten -noiopad; check -assert; select -assert-none t:DSP48E1 t:DSP48E2; tee -q -o \"$out/area.json\" stat -json"
    fi
    "${YOSYS:-yosys}" -p "read_slang -j 1 --top r1_system ${sources[*]}; hierarchy -check -top r1_system; proc; opt; check -assert; select -assert-none t:\$mul t:\$macc t:\$div t:\$mod t:\$pow; stat; $extra"
    exit
fi
verilator -Wno-fatal --cc --top-module r1_system --Mdir "$out/obj" -CFLAGS "-O3 -march=native" "${sources[@]}" --exe "$PWD/hardware/r1_system/sim.cpp"
make -j3 -s OPT_FAST="-O3 -march=native" -C "$out/obj" -f Vr1_system.mk Vr1_system
