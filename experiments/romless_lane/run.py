"""Build a ROM-free polynomial variant of the companion real EML lane in a scratch directory."""
import argparse
import json
from pathlib import Path
import re
import subprocess

import numpy as np
from numpy.polynomial import Chebyshev, Polynomial


def polynomial(name, width, low, high, center, function):
    # Coefficients become literal operands in separate pipeline stages.
    p = Chebyshev.interpolate(function, 11, domain=[low, high]).convert(kind=Polynomial)
    coeff = np.rint(p.coef * 2**34).astype(np.int64)
    def literal(value):
        return ("-" if value < 0 else "") + f"36'sd{abs(value)}"
    lines = [f"module {name}(input clk, input [{width}:0] location, output [35:0] result);",
             "reg signed [35:0] arg0;",
             f"always @(posedge clk) arg0 <= ($signed({{1'b0,location}}) <<< {34-width}) - {literal(round(center*2**34))};",
             f"wire signed [35:0] h0 = {literal(coeff[-1])};"]
    for i, c in enumerate(coeff[-2::-1], 1):
        lines += [f"wire signed [71:0] prod{i} = h{i-1} * arg{i-1};",
                  f"reg signed [35:0] h{i};",
                  f"always @(posedge clk) h{i} <= {literal(c)} + ((prod{i} + 72'sd8589934592) >>> 34);"]
        if i < 11:
            lines += [f"reg signed [35:0] arg{i};",
                      f"always @(posedge clk) arg{i} <= arg{i-1};"]
    return "\n".join(lines + ["assign result = h11;", "endmodule\n"])


def replace_table(source, instance, new_module):
    pattern = r'quadratic_table\s*#\([^;]+?\)\s*' + instance + r'\s*\('
    source, count = re.subn(pattern, new_module + ' ' + instance + ' (', source)
    if count != 1:
        raise ValueError(f"Expected one {instance} instance")
    return source


def run(chip, work, verilator, yosys):
    lane = chip / "rtl/lane"
    work.mkdir(parents=True, exist_ok=True)
    if not (work / "build").exists():
        (work / "build").symlink_to(chip / "build", target_is_directory=True)
    exp = (lane / "eml_exponential.v").read_text().split("endmodule", 1)[0] + "endmodule\n"
    exp = replace_table(exp, "exp2_table", "poly_exp2").replace("module exp_magnitude", "module poly_magnitude")
    log = replace_table((lane / "eml_real_lane.v").read_text(), "log_table", "poly_log_ratio")
    log = log.replace("eml_real_logarithm", "poly_logarithm").replace("eml_real_lane", "poly_lane")
    log = log.replace("exp_magnitude exp_inst", "poly_magnitude exp_inst")
    def log_ratio(t):
        x = t + .125
        return np.divide(np.log1p(x), x, out=np.ones_like(x), where=x != 0)
    body = polynomial("poly_exp2", 34, -.5, .5, .5, lambda t: np.exp2(t+.5))
    body += polynomial("poly_log_ratio", 24, -.375, .375, .625, log_ratio)
    (work/"poly.v").write_text(body + exp + log)
    sources = [str(lane / f) for f in ("eml_lane_blocks.v", "eml_exponential.v", "eml_real_lane.v")] + ["poly.v"]
    inc = [f"-I{lane}", f"-I{chip/'build/lane'}"]
    src = Path(__file__).resolve().parent
    with (work/"build.log").open("w") as log:
        subprocess.run([verilator, "--cc", "--exe", "--build", "-j", "4", "-Wno-fatal",
                        "--top-module", "compare_lanes", *inc, *sources,
                        src/"compare_lanes.v", src/"bench.cpp"], cwd=work, stdout=log, stderr=log, check=True)
    subprocess.run([work/"obj_dir/Vcompare_lanes"], cwd=work, check=True)
    if yosys:
        for top in ("eml_real_lane", "poly_lane"):
            script = "read_verilog -defer -sv " + " ".join(inc+sources)
            script += f"; synth_xilinx -family xc7 -noiopad -top {top}; tee -o {top}.json stat -json"
            with (work/f"{top}.log").open("w") as log:
                subprocess.run([yosys, "-p", script], cwd=work, stdout=log, stderr=log, check=True)
            counts = json.loads((work/f"{top}.json").read_text())["design"]["num_cells_by_type"]
            print(top, {k:v for k,v in counts.items() if k.startswith(("DSP","RAMB","LUT","FD"))}, flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("chip", type=Path)
    ap.add_argument("scratch", type=Path)
    ap.add_argument("--verilator", default="verilator")
    ap.add_argument("--yosys")
    args = ap.parse_args()
    run(args.chip.resolve(), args.scratch.resolve(), args.verilator, args.yosys)
