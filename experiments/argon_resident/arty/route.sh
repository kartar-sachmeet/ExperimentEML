#!/usr/bin/env bash
# Build in a scratch directory. No programming or external communication.
set -eu
src=$(realpath "$(dirname "$0")")
out=$(realpath -m "$2")
mkdir -p "$out"
python "$src/../../argon_synthesis.py" "$1" "$out" --top argon_arty --elaborate-only --yosys "${YOSYS:-yosys}"
cd "$out"
"${YOSYS:-yosys}" -p "
read_rtlil design.il
synth_xilinx -family xc7 -top argon_arty -json board.json" > "$out/synthesis.log"
"${NEXTPNR:-nextpnr-xilinx}" --device xc7a100tcsg324-1 -o "xdc=$src/arty.xdc" \
    --json "$out/board.json" --freq 100 --seed 2 --placer static --router router2 --threads 8 --timing-allow-fail \
    --report "$out/route.json" -o "fasm=$out/board.fasm" > "$out/route.log" 2>&1
