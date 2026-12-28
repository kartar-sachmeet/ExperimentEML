"""Direct32-only edits to a fresh pinned overlay, before reference-clock staging."""
import hashlib
import re
from pathlib import Path

from .reference_clock import replace

HERE = Path(__file__).parent
TIMING_SHA = "f21fd282e5bc96f228fc02ba3c07a09726ad11e8014d7162340339bf0b04c2d6"


def constraints(directory):
    timing = directory / "cl_timing_user.xdc"
    if hashlib.sha256(timing.read_bytes()).hexdigest() != TIMING_SHA:
        raise ValueError("unexpected cl_timing_user.xdc")
    # Remove only R1 FIFO launches from the HDK cut. Preserve every other
    # source and the original destination expression, including SmartConnect.
    key = "NAME=~ *gnuram_async_fifo.xpm_fifo_base_inst*"
    replace(timing, key, key + " && NAME !~ *CL_DRAM_HBM_DMA_AXI_MSTR/*/fifo/*"
            " && NAME !~ *CL_HBM/*native_r1*.ar_fifo/fifo/*"
            " && NAME !~ *CL_HBM/*native_r1*.r_fifo/fifo/*")


def floorplan(path):
    # Each child fits within a full clock region of the pinned SLR0 parent.
    with path.open("a") as f:
        for port, region in enumerate(("X4Y0", "X5Y0", "X6Y0", "X7Y0"), 28):
            block = f"r1_return_{port}"
            scope = rf"WRAPPER/CL/CL_HBM/.*\.native_r1\[{port}\]\.r_fifo"
            f.write(f"""
create_pblock {block}
resize_pblock {block} -add {{CLOCKREGION_{region}:CLOCKREGION_{region}}}
set_property PARENT pblock_CL_SLR0 [get_pblocks {block}]
set_property IS_SOFT TRUE [get_pblocks {block}]
add_cells_to_pblock {block} [get_cells -hierarchical -regexp {{{scope}}}]
""")


def scratch(path):
    # Preserve the original source and its archive comparison. Substitute only
    # the array process in the staged executor, retaining write_word and we.
    replace(path, """    reg [63:0] ram [0:SIZE-1];
    reg [AW-1:0] rd,wr;
    reg [63:0] mem,wd;
    reg we;
    always @(posedge clk) begin
        mem <= ram[rd];
        if (we && !rst) ram[wr] <= wd;
    end""", """    reg [AW-1:0] rd,wr;
    reg [63:0] wd;
    wire [63:0] mem;
    reg we;
    if (SIZE != 316288 || BANKS != 16 || CAP != 131072)
        initial $fatal(1,"unsupported Direct32 scratch geometry");
    r1_scratch_candidate #(.LATENCY(SCRATCH_LATENCY)) scratch(.clk,.rst,.rd,.wr,.wd,.we,.mem);""")


def guarded_crossing(path):
    replace(path, "input wire pop\n", "input wire pop, output wire wbusy,rbusy\n")
    replace(path, "wire full, empty, wbusy, rbusy;", "wire full, empty;")
    replace(path, "module r1_shell(", """module r1_shell(
    input wire stop_ref, trip_main, online, flush_main, flush_ref,""")
    # stop_ref includes cold, sticky core trip and the peer release handshake.
    replace(path, ".aresetn(!slow_rst)", ".aresetn(!stop_ref)")
    replace(path, """    xpm_cdc_async_rst #(.DEST_SYNC_FF(8),.RST_ACTIVE_HIGH(1))
        sync_reset(.src_arst(rst),.dest_clk(slow),.dest_arst(slow_rst));""", "")
    text = path.read_text()
    start = text.index("    // The HDK decoder")
    end = text.index("    assign cl_axi_mstr_bus.arid", start)
    text = text[:start] + (HERE / "reset_candidate/control.svh").read_text() + text[end:]
    text = text.replace("(slow,slow_rst,aclk,", "(slow,flush_ref,aclk,")
    text = text.replace("(aclk,rst,slow,", "(aclk,flush_main,slow,")
    # No new master issuances after a trip. Keep previously presented AXI
    # beats stable. The supervisor must isolate the peer before reconfiguration.
    for ch in ("ar", "aw", "w"):
        text = text.replace(f",bus.{ch}valid,", f",!stop_ref && bus.{ch}valid,")
    for ch in ("r", "b"):
        text = text.replace(f",bus.{ch}ready);", f",!stop_ref && bus.{ch}ready);")
    text, n = re.subn(r"(r1_channel #\(\d+\) \w+\([^;]+)\);", r"\1,,);", text)
    if n != 7:
        raise ValueError("expected seven master queues")
    path.write_text(text)
