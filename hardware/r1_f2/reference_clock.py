"""Generate a separate HDK candidate using the 100 MHz reference clock."""
from pathlib import Path
import sys


def replace(path, old, new):
    text = path.read_text()
    if text.count(old) != 1:
        raise ValueError(old)
    path.write_text(text.replace(old, new))


def generate(overlay, divide=False):
    design = overlay / "design"
    replace(design / "cl_mem_perf.sv", "r1_shell CL_DRAM_HBM_DMA_AXI_MSTR\n  (",
            "r1_shell CL_DRAM_HBM_DMA_AXI_MSTR\n  (\n    .slow(gen_clk_hbm_ref),")
    source = design / "r1/r1_r1_f2_crossing.sv"
    replace(source, ".RELATED_CLOCKS(1)", ".RELATED_CLOCKS(0)")
    replace(source, "input wire aclk,aresetn", "input wire slow,aclk,aresetn")
    guarded = (design / "r1/r1_reset_candidate_guard.sv").exists()
    if guarded and divide:
        raise ValueError("guard requires the undivided HBM reference clock")
    # Guarded native wiring supplies supervisor.ready_ref on this port.
    ready = "    assign hbm_sync = hbm_ready;" if guarded else """    xpm_cdc_single #(.DEST_SYNC_FF(3), .SRC_INPUT_REG(0)) hbm_cross(
        .src_clk(aclk),.src_in(hbm_ready),.dest_clk(slow),.dest_out(hbm_sync));"""
    reset = "" if guarded else "    wire slow_rst;\n"
    replace(source, """    wire slow, slow_rst;
    wire rst = !aresetn;
    BUFGCE_DIV #(.BUFGCE_DIVIDE(3), .SIM_DEVICE("ULTRASCALE_PLUS"))
        divider(.I(aclk),.O(slow),.CE(1'b1),.CLR(1'b0));""", reset + """    wire rst = !aresetn;
    wire ddr_sync, hbm_sync;
    xpm_cdc_single #(.DEST_SYNC_FF(3), .SRC_INPUT_REG(0)) ddr_cross(
        .src_clk(aclk),.src_in(ddr_ready),.dest_clk(slow),.dest_out(ddr_sync));
""" + ready)
    if divide:
        replace(source, "input wire slow,aclk", "input wire refclk,aclk")
        replace(design / "cl_mem_perf.sv", ".slow(gen_clk_hbm_ref)", ".refclk(gen_clk_hbm_ref)")
        replace(source, "    wire slow_rst;", """    wire slow, slow_rst;
    BUFGCE_DIV #(.BUFGCE_DIVIDE(2), .SIM_DEVICE("ULTRASCALE_PLUS"))
        divider(.I(refclk),.O(slow),.CE(1'b1),.CLR(1'b0));""")
    replace(source, "    cfg_bus_t cfg();", "    cfg_bus_t cfg();\n    assign cfg.user = '0;")
    replace(source, ".ddr_ready,.hbm_ready,", ".ddr_ready(ddr_sync),.hbm_ready(hbm_sync),")
    replace(source, "The two clocks share\n// a source.", "Independent clock domains.")


if __name__ == "__main__":
    generate(Path(sys.argv[1]), "--divide" in sys.argv[2:])
