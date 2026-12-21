#!/usr/bin/env bash
set -euo pipefail
out=$(realpath -m "${1:?output directory}")
cd "$(dirname "$0")/../.."
obj="$out/r1_obj"
mkdir -p "$obj"
# Resolve readmemh at build time so callers can load the library from any cwd.
sed "s|\"hardware/|\"$PWD/hardware/|g" hardware/qwen_hbm/tile_bank.sv > "$obj/tile_bank.sv"
verilator --cc -DQWEN_FAST --top-module tile_bank --Mdir "$obj" \
  hardware/qwen_fixed/qf_pe.v "$obj/tile_bank.sv" \
  -CFLAGS "-O3 -fPIC" -LDFLAGS "-shared -Wl,-Bsymbolic" \
  --exe "$PWD/hardware/qwen_hbm/r1_tile.cpp" -o "$out/tile.so"
make -j3 -C "$obj" -f Vtile_bank.mk
