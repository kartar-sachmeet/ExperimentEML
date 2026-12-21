#!/usr/bin/env bash
# Run at the repository root in an offline environment with local R1 fixtures.
set -euo pipefail
cd "$(dirname "$0")/../.."
out=$(realpath -m "${1:?scratch directory}")
mkdir -p "$out" docs/research/r1_local
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 HF_HUB_OFFLINE=1
export TMPDIR="$out"
case "${2:?select inference, precision, silicon, training or control}" in
inference)
    image=$(realpath "${3:?R1 channel image}")
    fixture=$(realpath "${4:?R1 fixture}")
    export R1_SHARED=1 R1_PAGED=1 R1_BANKS=2
    for k in base short; do
        export R1_SHORT=0
        if [[ $k == short ]];then export R1_SHORT=1;fi
        bash hardware/r1_exec/test.sh
        hardware/r1_system/build.sh "$out/$k"
        "$out/$k/obj/Vr1_system" "$image" "$fixture/constants.bin" "$out/$k/out.bin" 1 2 --fixed-64 >"$out/$k/full.log" 2>&1
    done
    R1_SHORT=1 R1_BUFFERED=1 bash hardware/r1_f2/atg.sh "$out/atg" "$image" "$fixture" >"$out/atg.log" 2>&1
    bash hardware/r1_local/map.sh "$out/map"
    python -m hardware.r1_local.report "$out" "$fixture/gold.json" "$out/map/map.json"
    ;;
precision)
    for bits in 8 6 4; do python -m hardware.r1_local.precision "$bits"; done
    ;;
silicon)
    bash hardware/r1_local/asic.sh "$out"
    for mode in direct pipeline; do
        flags=()
        if [[ $mode == pipeline ]];then flags=(-DPE_PIPE -CFLAGS "-DPE_PIPE");fi
        verilator --cc --build -j 2 "${flags[@]}" --top-module check_pe hardware/r1_local/{pe,check_pe}.sv \
            --Mdir "$out/$mode" --exe "$PWD/hardware/r1_local/check_pe.cpp"
        python -m hardware.r1_local.accuracy "$out/$mode/Vcheck_pe"
        if [[ $mode == direct ]]; then cp docs/research/r1_local/accuracy.json "$out/direct.json"; fi
    done
    cmp "$out/direct.json" docs/research/r1_local/accuracy.json
    ;;
training)
    verilator --cc --build -j 2 -Wno-fatal --top-module champion_adamw_unit \
        hardware/eml_training/b1_gpt_barrel_backward/champion_{bwd_cell,adamw_unit}.v \
        --Mdir "$out/update" --exe "$PWD/hardware/r1_local/update.cpp"
    python -m hardware.r1_local.training "$out/update/Vchampion_adamw_unit"
    python -c 'from hardware.r1_cpu_block import bench; from pathlib import Path; bench.REPORT=Path("docs/research/r1_local/block.json"); bench.main()'
    ;;
control)
    hdk=$(realpath "${3:?fresh disposable HDK}")
    export R1_SHORT=1 R1_BUFFERED=1
    python -m hardware.r1_cloud.prepare "$hdk" ref_h0
    bash hardware/r1_f2/check_hdk.sh "$hdk" "$out/check"
    bash hardware/r1_f2/check_overlay.sh "$hdk" "$out/overlay"
    ;;
*) exit 2 ;;
esac
