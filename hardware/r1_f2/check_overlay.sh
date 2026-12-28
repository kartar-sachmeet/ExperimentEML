#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
hdk=$(realpath "${1:?AWS hdk directory containing generated overlay}")
out=$(realpath -m "${2:?scratch directory}")
mkdir -p "$out"
cl="$hdk/cl/examples/cl_r1_64"
list="$cl/verif/scripts/top.vcs.f"
# Load the generated source names and defines, excluding shell files.
awk -v root="$cl" '
  /^\+define\+/ {print}
  /\/design\/r1\// {sub(/^\$\{CL_DIR\}/,root);print}
' "$list" > "$out/files"
if grep -q r1_scratch_candidate.sv "$out/files"; then
    echo hardware/r1_f2/scratch_candidate/model.sv >> "$out/files"
fi
verilator -DR1_DIRECT_CFG --binary -j 3 -Wno-fatal --top-module tb --Mdir "$out/obj" \
    "$hdk/common/lib/interfaces.sv" "$hdk/cl/examples/cl_dram_hbm_dma/design/cl_dram_dma_pkg.sv" \
    -f "$out/files" hardware/r1_f2/control_fixture.sv "$cl/verif/tests/test_r1_control.sv"
"$out/obj/Vtb"
