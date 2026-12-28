"""Stage the generated simulation overlay for the HDK name and path checks."""
import hashlib
import shutil
import sys
from pathlib import Path


def stage(overlay):
    overlay = overlay.resolve()
    # The HDK requires basename(CL_DIR) == synthesis top, and resolves
    # shared resources by walking a fixed number of parent directories.
    root = overlay.parents[1] / "r1stage"
    root.mkdir()
    build = root / "cl_mem_perf"
    build.mkdir()
    (root / "cl_dram_hbm_dma").symlink_to("../examples/cl_dram_hbm_dma")
    for folder in ("design", "build"):
        shutil.copytree(overlay / folder, build / folder, symlinks=True)
    # Shared HDK sources change the compilation unit's default net type.
    # Restore the same convention used by the standalone build.
    for source in (build / "design/r1").glob("*.sv"):
        source.write_text("`default_nettype wire\n" + source.read_text())
    for name in ("cl_mem_hbm_axi4", "cl_mem_hbm_wrapper", "cl_mem_pcis_dec"):
        source = build / "design" / (name + ".sv")
        source.write_text('`include "cl_mem_perf_defines.vh"\n' + source.read_text())
    # The example pins the tiny replaced master to SLR1. The R1 wrapper
    # alone needs more RAM than that region. Keep the parent pblock_CL.
    floorplan = build / "build/constraints/xdma_shell_cl_pnr_user.xdc"
    data = floorplan.read_bytes()
    if hashlib.sha256(data).hexdigest() != (
        "c9ddcfc7117d309a174318492cdc1fa7bfb5d441fa4a8712334d1a5ed6df9870"
    ):
        raise ValueError("unexpected floorplan")
    updated = b"".join(
        line for line in data.splitlines(keepends=True)
        if b"WRAPPER/CL/CL_DRAM_HBM_DMA_AXI_MSTR " not in line
    )
    if hashlib.sha256(updated).hexdigest() != (
        "d3a774a0825c2d45432e37dc878af901a0c1bce3445566f0e3af32e28772dc33"
    ):
        raise ValueError("unexpected SLR1 assignment")
    floorplan.write_bytes(updated)
    if (build / "design/r1/r1_r1_f2_direct32.sv").exists():
        from hardware.r1_f2.direct_signoff import floorplan as add_returns
        add_returns(floorplan)
    return build


if __name__ == "__main__":
    print(stage(Path(sys.argv[1])))
