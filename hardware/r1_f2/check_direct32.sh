#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
if [[ -n ${1:-} ]]; then
    out=$(realpath -m "$1")
    mkdir -p "$out"
else
    out=$(mktemp -d "${TMPDIR:-/tmp}/r1-direct32.XXXXXXXX")
    trap 'rm -rf "$out"' EXIT
fi
verilator --cc --build -j 4 --Mdir "$out/unit" --top-module r1_direct32 \
    direct32.sv --exe "$PWD/check_direct32.cpp"
"$out/unit/Vr1_direct32"
