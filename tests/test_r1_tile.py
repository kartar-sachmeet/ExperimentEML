"""Cycle-level qualification of the local tile. No model or network needed."""
import math
from pathlib import Path
import random
import shutil
import subprocess

import numpy as np
import pytest

from hardware.r1_local.accuracy import encode

ROOT = Path(__file__).resolve().parents[1]
Q = 1 << 22


def signed8(v):
    return (v & 127) - (v & 128)


def reference(op, pairs, minus):
    if op == 3:
        terms = [(w - x if minus else w + x) / Q for x, w in pairs]
        peak = max(terms)
        return round(Q * (peak + math.log(sum(math.exp(t - peak) for t in terms))))
    total = 0
    for x, w in pairs:
        if op == 1:
            total += signed8(x) * signed8(w)
        elif op == 0:
            a, b = x & 127, w & 127
            if a and b:
                octave, frac = divmod(a + b - 2, 8)
                mag = round(16384 * 2 ** (-frac / 8)) >> octave
                total += -mag if (x ^ w) & 128 else mag
        else:
            def decode(v):
                return (-1 if v & 32768 else 1) * math.ldexp(
                    1 + (v & 127) / 128, ((v >> 7) & 255) - 127)
            total += math.trunc(16384 * decode(x) * decode(w))
    return total


def vectors(pipe, fixed=None):
    rng = random.Random(713)
    lines = []

    def cycle(reset=0, valid=0, run=0, index=0, x=0, w=0, op=0, minus=0,
              ready=0, idle=1, response=0, error=0, value=0, tol=0):
        fields = (reset, valid, run, index, x & 0xffffffff, w & 0xffffffff,
                  op, minus, ready, idle, response, error, value, tol)
        lines.append(" ".join(map(str, fields)))

    def reduce(op, row, minus=0):
        if fixed is not None and op != fixed:
            return
        n = len(row)
        value = reference(op, row, minus)
        latency = 2*n + 9 if op == 3 else n + 1 + int(pipe)
        cycle(valid=1, run=1, index=n-1, op=op, minus=minus, idle=0)
        # Try writes and conflicting starts during execution and response stalls.
        for i in range(latency + 3):
            cycle(valid=1, run=i % 2, x=77, w=91, op=op ^ 3, minus=1-minus,
                  idle=0, response=int(i >= latency-1), value=value,
                  tol=8 if op == 3 else 0)
        cycle(ready=1)

    cycle(reset=1, idle=0)
    cycle(valid=1, index=1)
    cycle(valid=1, run=1, index=1, idle=0, response=1, error=1)
    cycle(ready=1)
    for op in (3, 0, 1, 2, 3):
        def sample():
            if op == 3:
                return rng.randrange(-5*Q, 5*Q)
            if op == 2:
                return rng.choice([0, 0x3f80, rng.randrange(0x3900, 0x3f80)]) | rng.choice([0, 32768])
            return rng.randrange(256)
        row = [(sample(), sample()) for _ in range(16)]
        if op == 0:
            row[:4] = [(1, 1), (0, 5), (129, 2), (127, 255)]
        if op == 1:
            row[:3] = [(128, 127), (128, 128), (0, 255)]
        for j in reversed(range(16)):
            cycle(valid=1, index=j, x=row[j][0], w=row[j][1])
        for n in range(1, 17):
            reduce(op, row[:n], n % 2)
        row[0] = (0, 0)
        cycle(valid=1)
        reduce(op, row)
    # The same normalized real vectors go through all three existing encoders.
    for _ in range(32):
        operands = []
        for _ in range(2):
            values = np.array([rng.uniform(-1, 1) for _ in range(16)], dtype=np.float32)
            packed, _scale = encode(values)
            operands.append(np.frombuffer(packed, dtype=np.uint32).tolist())
        for op, shift, mask in [(0, 8, 255), (1, 0, 255), (2, 16, 65535)]:
            row = [((x >> shift) & mask, (w >> shift) & mask)
                   for x, w in zip(*operands)]
            for j, (x, w) in enumerate(row):
                cycle(valid=1, index=j, x=x, w=w)
            reduce(op, row)

    # Repeated equal terms and a result beyond signed 32-bit range.
    for j in range(16):
        cycle(valid=1, index=j, x=300*Q, w=300*Q)
    reduce(3, [(300*Q, 300*Q)] * 16)
    reduce(3, [(300*Q, 300*Q)] * 16, 1)
    # Abort while the exp pipeline is live. Reset invalidates the store.
    cycle(valid=1, run=1, index=15, op=3, idle=0)
    for _ in range(19 if fixed in (None, 3) else 5):
        cycle(idle=0)
    cycle(reset=1, idle=0)
    cycle(valid=1, run=1, idle=0, response=1, error=1)
    cycle(ready=1)
    cycle(valid=1, x=-Q, w=-Q)
    reduce(3, [(-Q, -Q)])
    return "\n".join(lines) + "\n"


@pytest.mark.parametrize("pipe,fixed", [(True, None), (False, None)] + [(True, i) for i in range(4)])
def test_tile(tmp_path, pipe, fixed):
    if not shutil.which("verilator"):
        pytest.skip("Verilator required for RTL simulation")
    subprocess.run([
        "verilator", "--cc", "--build", "-j", "2", "--timescale", "1ns/1ps",
        "-Wno-WIDTH", "--top-module", "r1_tile", "--Mdir", str(tmp_path),
        *([] if fixed is None else [f"-GFORMAT={fixed}"]),
        *(["-DPE_PIPE"] if pipe else []), "hardware/r1_local/pe.sv",
        "hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v",
        "hardware/r1_tile/tile.sv", "--exe", str(ROOT / "hardware/r1_tile/check.cpp"),
    ], cwd=ROOT, check=True)
    subprocess.run([tmp_path / "Vr1_tile"], input=vectors(pipe, fixed), text=True,
                   cwd=ROOT, check=True, timeout=15)
