#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
out=$(realpath "$1")
shift
w=${WEIGHT_BITS:-34}
case "$w" in
  14) prefix=compact ;;
  34) prefix=bank ;;
  *) exit 2 ;;
esac
for n in ${@:-1 4 16 32 64 128}; do
  tmp=$(mktemp -d)
  trap 'rm -rf "$tmp"' EXIT
  verilator --cc -Wno-fatal --top-module bank --Mdir "$tmp" -GW="$w" -GN="$n" -CFLAGS "-O3 -DLANES=$n" \
    hardware/qwen_fixed/qf_pe.v hardware/qwen_stream/bank.sv --exe "$PWD/hardware/qwen_stream/bank.cpp" --build -j 3 > "$out/build${prefix}$n.log" 2>&1
  "$tmp/Vbank" "$out/$prefix.bin" | tee "$out/$prefix$n.txt"
  rm -rf "$tmp"
done
