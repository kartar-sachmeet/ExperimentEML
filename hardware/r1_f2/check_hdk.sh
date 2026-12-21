#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
hdk=$(realpath "${1:?AWS hdk directory}")
out=$(realpath -m "${2:?scratch directory}")
mkdir -p "$out"
R1_PAGED=1 R1_SHARED=1 R1_BANKS=2 hardware/r1_system/build.sh "$out" f2-list >"$out/files"
cat >"$out/ports.sv" <<'SV'
module ports(input wire aclk,aresetn,ddr_ready,hbm_ready);
    axi_bus_t cl_axi_mstr_bus();
    cfg_bus_t axi_mstr_cfg_bus();
    r1_f2_hdk dut(.*);
endmodule
SV
verilator --lint-only -Wno-fatal --top-module ports -f "$out/files" \
    "$hdk/common/lib/interfaces.sv" "$hdk/cl/examples/cl_dram_hbm_dma/design/cl_dram_dma_pkg.sv" \
    hardware/r1_f2/{bridge,atg,hdk}.sv "$out/ports.sv"
verilator --cc --build -j 3 --Mdir "$out/bridge" --top-module r1_f2_read \
    hardware/r1_f2/bridge.sv --exe "$PWD/hardware/r1_f2/check_bridge.cpp"
"$out/bridge/Vr1_f2_read"
if [[ ${R1_BUFFERED:-0} == 1 ]]; then
    verilator --cc --build -j 2 --Mdir "$out/paired" --top-module r1_f2_read \
        -DR1_BUFFERED -CFLAGS "-DR1_BUFFERED" hardware/r1_f2/bridge.sv --exe "$PWD/hardware/r1_f2/check_bridge.cpp"
    "$out/paired/Vr1_f2_read"
    verilator --cc --build -j 2 --Mdir "$out/queue" --top-module r1_line_queue \
        -DR1_BUFFERED hardware/r1_f2/bridge.sv --exe "$PWD/hardware/r1_f2/check_queue.cpp"
    "$out/queue/Vr1_line_queue"
fi
