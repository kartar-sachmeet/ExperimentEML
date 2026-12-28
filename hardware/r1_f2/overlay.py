"""Create a separate R1 copy beside CL_MEM_PERF in a disposable F2 HDK checkout."""

import hashlib
import os
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

PIN = "c0671419010779e0ebcc136987ba2c8fd167b063"
TOP = "design/cl_mem_perf.sv"
ENC = "build/scripts/encrypt.tcl"
SYN = "build/scripts/synth_cl_mem_perf.tcl"
SIM = "verif/scripts/top."
COMMON = "17382e7475558a8f8a292016d8ab1e4a6b11501b6742826677aa1758d9d45144"
HASHES = {
    TOP: "c2f46b14d0ad66585628af5910ae192576309cc43c49791c8dd59b2edb3a8998",
    ENC: "74dae0690e1ef9eb2c6f622038e60dc33af127a6a7a4830bb05b9e48850402b7",
    SYN: "e4509a69597a5cf32aba51f7341f4efa1b7545608c505b064aedb7b22ff463c4",
    SIM + "vcs.f": COMMON,
    SIM + "questa.f": COMMON,
    SIM + "vivado.f": "1e4ac819e9e12934a001c8dd4d56f67e8e0e15131360415c2927a2f5dcdc235a",
    SIM + "xsim.f": "63b019c0e8ccb45883a0b86bd84a9ba395e202a53d9a18b97ab592590044711d",
}


def rtl_name(module):
    return f"r1_{module.parent.name}_{module.stem}.sv"


def simulation_list(text, simulator, defines, modules):
    root = "${CL_ROOT}" if simulator == "vivado" else "${CL_DIR}"
    option = {"vivado": "--define ", "xsim": "-define "}.get(simulator, "+define+")
    old = root + "/../cl_dram_hbm_dma/design/cl_dram_dma_axi_mstr.sv"
    if text.count(old) != 1:
        raise ValueError("unexpected HDK simulation list")
    files = [f"{root}/design/r1/{rtl_name(module)}" for module in modules]
    return "".join(option + x + "\n" for x in defines) + text.replace(old, "\n".join(files))


def prepare(hdk, *, native=False, direct=False, guarded=False, wide=False, log8=False, log8_v2=False,
            batch=1, rope_cache=False):
    if batch not in (1, 2, 4):
        raise ValueError("batch must be 1, 2, or 4")
    if batch in (2, 4) and not log8_v2:
        raise ValueError("B=2/B=4 requires Log8 v2")
    if log8_v2 and not log8:
        raise ValueError("Log8 v2 requires Log8")
    if log8 and not (direct and guarded and wide):
        raise ValueError("Log8 requires guarded Direct32 and wide scratch")
    if (guarded or wide) and not direct:
        raise ValueError("guarded reset and wide scratch require Direct32")
    if direct and not native:
        raise ValueError("direct32 requires native HBM")
    template = hdk / "cl/examples/cl_mem_perf"
    out = template.with_name("cl_r1_64")
    if out.exists():
        raise FileExistsError(out)
    for name, digest in HASHES.items():
        if hashlib.sha256((template / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"expected AWS revision {PIN} for {name}")
    with TemporaryDirectory(dir=template.parent) as work:
        tmp = Path(work) / "overlay"
        shutil.copytree(template, tmp, symlinks=True)
        env = dict(os.environ, R1_SHARED="1", R1_LOG8=str(int(log8)), R1_LOG8_V2=str(int(log8_v2)),
                   R1_VECTOR="1" if log8 else os.environ.get("R1_VECTOR", "0"),
                   R1_BANKS="16" if direct else "2", R1_PAGED="1")
        # B=1 lists never see R1_BATCH. B=2 adds dual.sv; B=4 adds quad.sv.
        env.pop("R1_BATCH", None)
        if batch in (2, 4):
            env["R1_BATCH"] = str(batch)
        flags = subprocess.check_output(
            ["hardware/r1_system/build.sh", work, "f2-list"], env=env, text=True,
        ).splitlines()
        defines = [x[2:] for x in flags if x.startswith("-D")]
        modules = [Path(x) for x in flags if not x.startswith("-D")]
        modules += [
            Path("hardware/r1_f2") / x for x in ("bridge.sv", "atg.sv", "hdk.sv", "crossing.sv")
        ]
        if native:
            defines.append("R1_HBM32")
            modules.append(Path("hardware/r1_f2") / ("direct32.sv" if direct else "hbm32.sv"))
        if guarded:
            defines.append("R1_GUARDED")
            modules.append(Path("hardware/r1_f2/reset_candidate/guard.sv"))
        if log8_v2:
            defines.extend(("R1_WIDE_SCRATCH", "R1_SCRATCH_L2"))
        if batch in (2, 4):
            # Map each context's 316,288x64 scratch onto 78 URAM288s (B=2: 156/960, B=4: 312/960)
            # instead of 618 RAMB36E2s to keep RAMB36E2 at ~12% while leaving B=1 unchanged.
            defines.append("R1_ULTRA_SCRATCH")
        if rope_cache:
            defines.append("R1_ROM_ROPE_CACHE")
        if wide:
            modules.append(Path("hardware/r1_f2/scratch_candidate/r1_scratch_candidate.sv"))
        (tmp / TOP).write_text(
            (tmp / TOP)
            .read_text()
            .replace(
                "cl_dram_dma_axi_mstr CL_DRAM_HBM_DMA_AXI_MSTR\n  (",
                "r1_shell CL_DRAM_HBM_DMA_AXI_MSTR\n  (\n    .ddr_ready(ddr_ready), .hbm_ready(hbm_ready),",
            )
        )
        if "r1_shell CL_DRAM" not in (tmp / TOP).read_text():
            raise ValueError("missing secondary master")
        design = tmp / "design/r1"
        design.mkdir()
        # Resolve all four ROM paths inside the checkout for Vivado's synthesis cwd.
        final = out.resolve() / "design/r1"
        if any(x in str(final) for x in ('"', "\\", "\n")):
            raise ValueError("unsupported checkout path")
        roms = [
            "qwen_fixed/exp.hex",
            "qwen_fixed/log.hex",
            "qwen_hbm/exp36.hex",
            "qwen_stream/mantissa.hex",
        ]
        for rom in roms:
            shutil.copyfile(Path("hardware") / rom, design / Path(rom).name)
        for module in modules:
            rtl = module.read_text()
            for rom in roms:
                rtl = rtl.replace("hardware/" + rom, str(final / Path(rom).name))
            with (design / rtl_name(module)).open("x") as target:
                target.write(rtl)
        with (tmp / ENC).open() as source:
            copy_lines = [
                "foreach rtl [glob $CL_DIR/design/r1/*.sv] {file copy -force $rtl $src_post_enc_dir}\n"
                if "/cl_dram_dma_axi_mstr.sv" in line
                else line
                for line in source
            ]
        (tmp / ENC).write_text("".join(copy_lines))
        (tmp / SYN).write_text(
            (tmp / SYN)
            .read_text()
            .replace(
                "-verilog_define XSDB_SLV_DIS",
                "-verilog_define {" + " ".join(["XSDB_SLV_DIS", *defines]) + "}",
            )
        )
        for simulator in ("vivado", "xsim", "questa", "vcs"):
            path = tmp / (SIM + simulator + ".f")
            path.write_text(simulation_list(path.read_text(), simulator, defines, modules))
        shutil.copyfile(
            Path(__file__).with_name("test_r1_control.sv"),
            tmp / "verif/tests/test_r1_control.sv",
        )
        if native:
            from hardware.r1_f2.native import connect
            connect(tmp, guarded=guarded)
        if direct:
            from .direct_signoff import constraints, scratch
            constraints(tmp / "build/constraints")
            if wide:
                scratch(design / "r1_r1_exec_r1_exec.sv")
        tmp.rename(out)
    return out


if __name__ == "__main__":
    print(prepare(Path(sys.argv[1]).resolve()))
