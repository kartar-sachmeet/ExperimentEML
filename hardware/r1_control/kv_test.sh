#!/usr/bin/env bash
set -eo pipefail
cd "$(dirname "$0")"
build=$(mktemp -d)
trap 'rm -rf "$build"' EXIT
for cap in 8 3 1; do
    verilator --cc --exe --build -j 4 --top-module r1_kv \
        --Mdir "$build/$cap" -GCAP="$cap" -CFLAGS "-DTEST_CAP=$cap" \
        kv.sv "$PWD/kv_test.cpp"
    "$build/$cap/Vr1_kv"
done
