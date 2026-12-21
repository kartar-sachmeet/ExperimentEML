#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
build=$(mktemp -d)
trap 'rm -rf "$build"' EXIT
verilator --cc --build -j 3 -Wno-fatal --top-module r1_shared_attention \
    --Mdir "$build/obj" hardware/qwen_fixed/qf_pe.v hardware/qwen_stream/stream.sv \
    hardware/r1_attention/shared.sv --exe "$PWD/hardware/r1_attention/test.cpp" \
    "$PWD/experiments/eml_lm_scaling/qwen_integer.cc" -CFLAGS "-fopenmp" -LDFLAGS "-fopenmp"
"$build/obj/Vr1_shared_attention" "$@"
