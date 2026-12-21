#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
sdk=$(realpath "${1:?aws-fpga SDK directory}")
out=$(realpath -m "${2:?scratch directory}")
image=$(realpath "${3:?image directory}")
fixture=$(realpath "${4:?fixture directory}")
mkdir -p "$out"
flags=()
case ${R1_HBM32:-0}:${R1_DIRECT32:-0} in
    0:0) ;;
    1:0) flags+=(-DR1_HBM32) ;;
    1:1) flags+=(-DR1_HBM32 -DR1_DIRECT32) ;;
    *) echo "Use 0 or 1 for both flags. R1_DIRECT32=1 requires R1_HBM32=1" >&2; exit 2 ;;
esac
gcc "${flags[@]}" -O2 -Wall -Wextra -Werror -I"$sdk/userspace/include" hardware/r1_f2/{host,mock_sdk}.c -o "$out/mock"
run=("$out/mock" --run-slot-0 "$image/channel0.bin" "$image/channel1.bin" "$fixture/constants.bin")
if R1_WRONG=1 "${run[@]}" 2>"$out/wrong"; then exit 1; fi
grep -F 'wrong image' "$out/wrong"
if [[ ${R1_HBM32:-0} == 1 ]]; then
    if R1_OTHER_LAYOUT=1 "${run[@]}" 2>"$out/layout"; then exit 1; fi
    grep -E 'wrong (DIRECT32|HBM32) image' "$out/layout"
    if R1_ALIAS=1 "${run[@]}" 2>"$out/alias"; then exit 1; fi
    grep -F 'DMA readback mismatch' "$out/alias"
fi
if R1_CORRUPT=1 "${run[@]}" 2>"$out/corrupt"; then exit 1; fi
grep -F 'DMA readback mismatch' "$out/corrupt"
if [[ ${R1_DIRECT32:-0} == 1 ]]; then
    # Move a beat between ports without changing the aggregate counter.
    if R1_SHIFT=1 "${run[@]}" >"$out/shift.log" 2>"$out/shift"; then exit 1; fi
    grep -F 'HBM port beat distribution' "$out/shift"
fi
"${run[@]}"
