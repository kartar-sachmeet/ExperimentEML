"""Generate and verify a middle-snapshot frame by simulating the complete UART link."""
import argparse
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from experiments.exp23_argon_fg_respa import C_SOURCE, HEADER_PATH


def verify(chip, out, verilator):
    src = Path(__file__).resolve().parent
    lane = chip / "rtl/lane"
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        (work / "exp23.c").write_text(C_SOURCE)
        shutil.copy(HEADER_PATH, work)
        subprocess.run([verilator, "--cc", "--exe", "--build", "-j", "4", "-MAKEFLAGS", "OPT_FAST=-O3",
                        "-Wno-fatal", "--top-module", "argon_arty", "--Mdir", work/"obj",
                        f"-I{lane}", f"-I{chip/'build/lane'}", "-CFLAGS", f"-O3 -march=native -I{work}",
                        src/"argon_arty.sv", src.parent/"argon_resident.sv", lane/"eml_lane_blocks.v",
                        lane/"eml_exponential.v", lane/"eml_real_lane.v", src/"uart_bench.cpp"],
                       cwd=chip, check=True)
        subprocess.run([work/"obj/Vargon_arty", out], cwd=chip, check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("chip", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--verilator", default="verilator")
    args = parser.parse_args()
    verify(args.chip.resolve(), args.output.resolve(), args.verilator)
