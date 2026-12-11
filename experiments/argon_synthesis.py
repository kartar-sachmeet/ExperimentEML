"""Verify the elaborated argon ROM images and map the core to Xilinx 7-series cells."""
import argparse
import json
from pathlib import Path
import subprocess


def words(path):
    return [int(line, 16) for line in path.read_text().split()]


def initial_block(name, width, values):
    lines = [f"    {name}[{i}] = {width}'h{word:x};" for i, word in enumerate(values)]
    return "initial begin\n" + "\n".join(lines) + "\nend"


def substitute(path, old, new, out):
    rtl = path.read_text()
    if rtl.count(old) != 1:
        raise ValueError(f"Unexpected ROM declaration in {path}")
    (out / path.name).write_text(rtl.replace(old, new))


def run(chip, out, yosys, top, use_eml, elaborate_only, buffered=False):
    src = Path(__file__).resolve().parent / "argon_trajectory"
    resident = src.parent / "argon_resident"
    lane = chip / "rtl/lane"
    tables = chip / "build/lane"
    out.mkdir(parents=True, exist_ok=True)
    # read_slang in this toolchain drops $readmemh. Use explicit initial
    # assignments in scratch copies and verify the elaborated memory contents.
    images = {"exp2": (81, words(tables / "exp2.hex")),
              "log": (80, words(tables / "log.hex")),
              "sine": (16, words(src / "sin_q15.hex"))}
    blocks = [f'if (ROM_FILE == "build/lane/{name}.hex") ' + initial_block("rom", *images[name])
              for name in ("exp2", "log")]
    substitute(lane / "eml_lane_blocks.v", "initial $readmemh(ROM_FILE, rom);",
               " else ".join(blocks), out)
    if top == "argon_trajectory":
        substitute(src / "argon_trajectory.sv", 'initial $readmemh("sin_q15.hex",sine);',
                   initial_block("sine", *images["sine"]), out)
    sources = [resident / "argon_resident.sv", out / "eml_lane_blocks.v",
               lane / "eml_exponential.v", lane / "eml_real_lane.v"]
    if top == "argon_trajectory":
        sources.append(out / "argon_trajectory.sv")
    if top == "argon_arty":
        sources.append(resident / "arty/argon_arty.sv")
    (out / "sources.f").write_text("\n".join([f'-I"{lane}"', f'-I"{tables}"',
                                              *(f'"{path}"' for path in sources)]))
    param = f"-G USE_EML={int(use_eml)} " if top == "argon_resident" else ""
    if buffered:
        param += "-G BUFFERED=1 "
    elaborate = f"read_slang --top {top} {param}-DSYNTHESIS -F sources.f"
    with (out / "elaboration.log").open("w") as log:
        subprocess.run([yosys, "-m", "slang", "-p", elaborate +
                        "; write_rtlil design.il; memory_collect; write_json memories.json"],
                       cwd=out, stdout=log, check=True)
    cells = json.loads((out / "memories.json").read_text())["modules"][top]["cells"]
    for stem, expected_count in (("sine", int(top == "argon_trajectory")), ("log", 2*use_eml), ("exp2", 2*use_eml)):
        width, values = images[stem]
        expected = "".join(f"{word:0{width}b}" for word in reversed(values))
        suffix = stem + "_table.rom" if stem != "sine" else stem
        inits = [cell["parameters"]["INIT"] for name, cell in cells.items() if name.endswith(suffix)]
        if inits != [expected] * expected_count:
            raise ValueError(f"Elaborated {stem} ROM differs from simulation image")
    if elaborate_only:
        return
    with (out / "synthesis.log").open("w") as log:
        subprocess.run([yosys, "-p", "read_rtlil design.il; synth_xilinx -family xc7 "
                        f"-noiopad -top {top}; tee -o stats.json stat -json"],
                       cwd=out, stdout=log, check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("chip", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--yosys", default="yosys")
    parser.add_argument("--top", choices=["argon_trajectory", "argon_resident", "argon_arty"],
                        default="argon_trajectory")
    parser.add_argument("--use-eml", choices=[0, 1], type=int, default=1)
    parser.add_argument("--elaborate-only", action="store_true")
    parser.add_argument("--buffered", action="store_true", help="Enable the buffered neighbor list")
    args = parser.parse_args()
    if args.buffered and args.top == "argon_arty":
        parser.error("The Arty wrapper instantiates the all-pairs core")
    if not args.use_eml and args.top != "argon_resident":
        parser.error("Only the standalone force core supports the Newton control")
    run(args.chip.resolve(), args.output.resolve(), args.yosys, args.top, args.use_eml, args.elaborate_only, args.buffered)
