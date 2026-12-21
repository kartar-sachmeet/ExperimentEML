#!/usr/bin/env bash
# Requires an overlay generated with the hbm32 variant.
set -euo pipefail
cd "$(dirname "$0")/../.."
hdk=$(realpath "${1:?prepared HDK}")
out=$(realpath -m "${2:?scratch}")
mkdir -p "$out"
design="$hdk/cl/examples/cl_r1_64/design"
python3 - "$design/cl_mem_hbm_axi4.sv" "$out/native_extract.svh" <<'PY'
import sys
from pathlib import Path
text = Path(sys.argv[1]).read_text()
def section(start, end):
    i = text.index(start)
    return text[i:text.index(end, i)]
Path(sys.argv[2]).write_text(
    section("  localparam NUM_OF_HBM_PORTS", "  generate") +
    section("    // The two SmartConnect clocks", "    cl_axi_sc_1x1_wrapper AXI_CONVERTER_AXI4_AXI3") +
    section("// Injected inside", "  cl_axi3_256b_reg_slice AXI3_REG_SLC_HBM_1") +
    section("    // Connect other channels", "    // HBM Wrapper"))
PY
src=("$hdk/common/lib/interfaces.sv" "$hdk/cl/examples/cl_dram_hbm_dma/design/cl_dram_dma_pkg.sv" "$PWD/hardware/r1_f2/test_native.sv")
if [[ ${3:-model} == xsim ]]; then
    sed '/^module r1_shell/,$d' "$design/r1/r1_r1_f2_crossing.sv" > "$out/channel.sv"
    cd "$out"
    xvlog -sv channel.sv "${src[@]}"
    xvlog "$XILINX_VIVADO/data/verilog/src/glbl.v"
    xelab -L xpm -L unisims_ver --timescale 1ns/1ps test_native glbl -s native_test
    xsim native_test -R >result.log
    grep -F 'PASS mux=15 ports=32 bursts=256 beats=4096' result.log
    ! grep -E '^(Fatal|ERROR|Error):' result.log
else
    verilator --binary -j 3 -DR1_MODEL_CDC -Wno-fatal -I"$out" --top-module test_native \
        --Mdir "$out/obj" "${src[@]}"
    "$out/obj/Vtest_native"
fi
