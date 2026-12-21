"""Generate matched vector/matrix fixtures and check the real SystemVerilog top."""
import json
from pathlib import Path
import re
import runpy
import subprocess
import sys

import numpy as np

from hardware.r1_local.accuracy import encode

ROOT = Path(__file__).resolve().parents[2]
RTL = ROOT / "hardware/r1_tile"
MODES = ("log8", "int8", "bf16")


def write_words(path, values, bits):
    with path.open("w") as file:
        for row in values:
            print("".join(f"{int(v) & ((1 << bits)-1):0{bits//4}x}" for v in reversed(row)), file=file)


def fixture(folder, mode):
    # All formats see the same real rows before independent max-normalization.
    rng = np.random.default_rng(713)
    raw = rng.uniform(-1, 1, (32 + 2*256, 16)).astype(np.float32)
    raw[0] = np.eye(16, dtype=np.float32)[0]
    raw[1] = [-1, 1, 0, 0.5]*4
    packed = np.stack([np.frombuffer(encode(row)[0], dtype=np.uint32) for row in raw])
    bits = 16 if mode == 2 else 8
    codes = ((packed >> (8, 0, 16)[mode]) & ((1 << bits)-1)).tolist()
    vectors, weights = codes[:32], codes[32:]
    reference = runpy.run_path(str(ROOT / "tests/test_r1_tile.py"))["reference"]
    golden = []
    for start in (0, 256):
        for x in vectors:
            golden.extend(reference(mode, zip(x, row), 0) for row in weights[start:start+256])
    write_words(folder/"golden.hex", np.array(golden).reshape(-1, 16), 32)
    write_words(folder/"vectors.hex", np.array(vectors).reshape(-1, 1), bits)
    write_words(folder/"weights.hex", np.array(weights).reshape(-1, 16, 16).transpose(0, 2, 1).reshape(-1, 16), bits)


def simulate(folder, mode, piped):
    folder.mkdir(parents=True, exist_ok=True)
    fixture(folder, mode)
    cmd = ["iverilog", "-g2012", "-s", "array_tb", f"-Parray_tb.FORMAT={mode}",
           "-o", "array.vvp"]
    if piped:
        cmd.append("-DPE_PIPE")
    cmd.extend([ROOT/"hardware/r1_local/pe.sv", RTL/"array.sv", RTL/"array_tb.sv"])
    build = subprocess.run(cmd, cwd=folder, capture_output=True, text=True, timeout=60)
    (folder/"build.log").write_text(build.stderr)
    if build.returncode:
        raise RuntimeError(build.stderr[-1800:])
    sim = subprocess.run(["vvp", "array.vvp"], cwd=folder, capture_output=True,
                         text=True, timeout=120)
    (folder/"sim.log").write_text(sim.stdout + sim.stderr)
    if sim.returncode or f"PASS format={mode} " not in sim.stdout:
        raise RuntimeError(sim.stdout + sim.stderr)
    return {line.split()[0]: {k: int(v) for k, v in re.findall(r"(\w+)=(\d+)", line)}
            for line in sim.stdout.splitlines() if line.startswith(("STREAM ", "STALL ", "PASS "))}


def benchmark(root):
    report = {}
    for schedule in ("direct", "pipe"):
        for i, mode in enumerate(MODES):
            name = f"{mode}-{schedule}"
            sample = simulate(root/name, i, schedule == "pipe")
            print(name, sample, flush=True)
            stats = json.loads((root/"map"/f"{name}.json").read_text())["design"]
            types = stats["num_cells_by_type"]
            assert stats["num_submodules"] == 256
            assert sum(v for k, v in types.items() if "_X" in k) == stats["num_cells"]
            sample.update(cells=stats["num_cells"], dff=types["DFF_X1"],
                          area_um2=stats["area"], sequential_um2=stats["sequential_area"])
            report[name] = sample
    (root/"results.json").write_text(json.dumps(report, indent=2)+"\n")


if __name__ == "__main__":
    benchmark(Path(sys.argv[1]).resolve())
