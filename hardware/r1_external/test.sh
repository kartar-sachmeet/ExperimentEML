#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
out=$(realpath -m "${1:?build directory}")
mkdir -p "$out"
for top in r1_external_kv r1_external_control; do
    flags=()
    if [[ $top == r1_external_kv ]]; then flags=(-CFLAGS -DBACKEND); fi
    verilator --cc --exe --build -j 3 -Wall -Wno-DECLFILENAME -DR1_EXTERNAL \
        --top-module "$top" --Mdir "$out/$top" "${flags[@]}" \
        hardware/r1_external/kv.sv hardware/r1_control/control.sv "$PWD/hardware/r1_external/test.cpp"
    "$out/$top/V$top" | tee "$out/$top.json"
done
verilator --binary -j 3 --top-module address_test --Mdir "$out/address" \
    hardware/r1_external/kv.sv hardware/r1_external/tests/address_test.sv
"$out/address/Vaddress_test"
