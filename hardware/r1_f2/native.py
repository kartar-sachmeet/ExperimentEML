"""Wire the R1 read ports into the HDK's native AXI3 kernel slot."""
import hashlib
from pathlib import Path

from .reference_clock import replace

HBM_SHA = "1d2f481fccb88785b891b87b3f45bd86f0b2d6d57663b216b7c537123d664b40"


def connect(overlay):
    design = overlay / "design"
    top = design / "cl_mem_perf.sv"
    path = design / "cl_mem_hbm_axi4.sv"
    if hashlib.sha256(path.read_bytes()).hexdigest() != HBM_SHA:
        raise ValueError("unexpected CL_MEM_HBM_AXI4 revision")
    source = path.read_text()
    start = source.index("    // Instantiate HBM Kernel Core")
    end = source.index("    // convert from interface to ports", start)
    fragment = Path(__file__).with_name("hbm32_kernel.svh").read_text()
    path.write_text(source[:start] + fragment + source[end:])

    converter = "    cl_axi_sc_1x1_wrapper AXI_CONVERTER_AXI4_AXI3"
    reset = Path(__file__).with_name("hbm32_reset.svh").read_text()
    replace(path, converter, reset + converter)
    replace(path, ".aresetn_250            (rst_n                          )",
            ".aresetn_250            (converter_reset_n              )")
    replace(path, ".o_hbm_ready            (o_hbm_ready                    )",
            ".o_hbm_ready            (raw_ready                      )")

    # Share a single port declaration with the RTL to prevent width drift.
    atg = (design / "r1/r1_r1_f2_atg.sv").read_text()
    ports = atg.split("`ifdef R1_HBM32\n", 1)[1].split("`endif", 1)[0]
    wires = ports.replace("output wire", "wire").replace("input wire", "wire")
    reverse = ports.replace("output wire", "IN").replace("input wire", "output wire")
    replace(path, "  input logic           clk_hbm_ref,",
            reverse.replace("IN", "input wire") + "  input logic           clk_hbm_ref,")
    names = "    .ha,.hl,.hv,.hr,.hack,.hvdata,.hend,.hd,.he,.h_owner,\n"
    anchor = "  r1_shell CL_DRAM_HBM_DMA_AXI_MSTR\n  (\n"
    replace(top, anchor, wires.replace(",\n", ";\n") + anchor + names)
    anchor = "  CL_HBM\n  (\n"
    replace(top, anchor, anchor + names)
