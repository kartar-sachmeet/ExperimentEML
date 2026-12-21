#!/usr/bin/env bash
# Usage: bash hardware/r1_parallel/swiglu_test.sh MODE SCRATCH < vectors
set -euo pipefail
ulimit -c 0
cd "$(dirname "$0")/../.."
mode=${1:?standalone, scalar or integrated}
out=${2:?scratch}
export TMPDIR="$out"
case "$mode" in
    standalone)
        top=r1_swiglu
        sources=(-DR1_VECTOR hardware/qwen_fixed/qf_pe.v hardware/qwen_stream/stream.sv
                 hardware/r1_parallel/swiglu.sv)
        ;;
    scalar|integrated)
        top=r1_exec
        export R1_SHORT=1 R1_VECTOR=0
        if [[ $mode == integrated ]]; then export R1_VECTOR=1; fi
        source hardware/r1_exec/files.sh
        sources+=(-CFLAGS -DEXEC_TEST)
        ;;
    *) exit 2 ;;
esac
if ! verilator --cc --build -j 1 -Wno-fatal --top-module "$top" --Mdir "$out/$mode" \
        "${sources[@]}" --exe "$PWD/hardware/r1_parallel/swiglu_test.cpp" \
        >"$out/$mode.log" 2>&1; then
    tail -50 "$out/$mode.log" >&2
    exit 1
fi
"$out/$mode/V$top"
