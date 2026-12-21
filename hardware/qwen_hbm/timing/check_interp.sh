#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
verilator --cc -DQF_CSA --top-module qf_interp --Mdir "$out" hardware/qwen_fixed/qf_pe.v \
  --exe "$PWD/hardware/qwen_hbm/timing/check_interp.cpp" --build -j 2 >&2
"$out/Vqf_interp"
