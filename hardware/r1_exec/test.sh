#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
source hardware/r1_exec/files.sh
build=$(mktemp -d)
trap 'rm -rf "$build"' EXIT
if [[ -z ${STREAM_SO:-} ]]; then
    bash hardware/qwen_stream/build.sh "$build"
    STREAM_SO="$build/stream.so"
fi
verilator --cc --build -j 3 --output-split 0 -Wno-fatal --top-module r1_exec \
    --Mdir "$build/obj" "${sources[@]}" --exe "$PWD/hardware/r1_exec/test.cpp" -LDFLAGS "-ldl"
"$build/obj/Vr1_exec" "$STREAM_SO"
