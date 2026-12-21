"""Compare the eight-lane schedule, the scalar executor and Qwen integer CPU."""
import ctypes as ct
import os
from pathlib import Path
import random
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
N = 8960
ONE = 1 << 32
MASK = (1 << 64) - 1


def inputs():
    # Same full input pair as hardware/r1_exec/test.cpp.
    def sample(i):
        return (i % 13 - 6) * 845512373

    yield [(sample(i), sample(i + 4)) for i in range(N)]
    gates = [0, 1, ONE // 2, ONE - 1, ONE, ONE + 1, 48 * ONE - 1,
             48 * ONE, 48 * ONE + 1, 64 * ONE, (1 << 63) - 1]
    ups = [0, 1, ONE // 3, ONE - 1]
    values = [(a * g, b * u) for g in gates for u in ups for a in (-1, 1) for b in (-1, 1)]
    rng = random.Random(0x516C75)
    values.extend((rng.randrange(-64 * ONE, 64 * ONE), rng.randrange(-8 * ONE, 8 * ONE))
                  for _ in range(N - len(values)))
    yield values


def vectors(folder):
    lib = folder / "integer.so"
    subprocess.run(["g++", "-std=c++17", "-O2", "-fPIC", "-shared", "-fopenmp",
                    "experiments/eml_lm_scaling/qwen_integer.cc", "-o", lib], cwd=ROOT,
                   env=dict(os.environ, TMPDIR=str(folder)), check=True)
    cpu = ct.CDLL(str(lib))

    def rom(name):
        path = ROOT / "hardware/qwen_fixed" / (name + ".hex")
        return (ct.c_uint64 * 512)(*(int(x, 16) for x in path.read_text().split()))

    cpu.init_rom.restype = None
    cpu.init_rom(rom("exp"), rom("log"), 1)
    cpu.binary_op.restype = ct.c_int64
    array = ct.c_int64 * N
    lines = []
    for pairs in inputs():
        gate, up = (array(*v) for v in zip(*pairs))
        result = array()
        if cpu.binary_op(gate, up, result, N, 2):
            raise ValueError("unexpected CPU overflow")
        lines.extend(f"{g & MASK:x} {u & MASK:x} {y & MASK:x}\n"
                     for g, u, y in zip(gate, up, result, strict=True))
    return "".join(lines)


@unittest.skipUnless(shutil.which("verilator") and shutil.which("g++"), "Verilator and g++ required")
class SwigluTests(unittest.TestCase):
    def run_mode(self, mode, cycles):
        with tempfile.TemporaryDirectory(dir="/dev/shm", prefix="r1-swiglu-") as tmp:
            run = subprocess.run(["bash", "hardware/r1_parallel/swiglu_test.sh", mode, tmp],
                                 input=vectors(Path(tmp)), text=True, stdout=subprocess.PIPE,
                                 cwd=ROOT, check=True, timeout=240)
            self.assertEqual(run.stdout.splitlines(),
                             [f"PASS batch {i} elements {N} cycles {cycles}" for i in range(2)])

    def test_pipeline(self):
        self.run_mode("standalone", 44810)

    def test_scalar(self):
        self.run_mode("scalar", 358404)

    @unittest.skipUnless("R1_VECTOR" in (ROOT / "hardware/r1_exec/files.sh").read_text(),
                         "optional parent integration absent")
    def test_integrated(self):
        self.run_mode("integrated", 44816)
