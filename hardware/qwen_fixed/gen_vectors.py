"""Random, zero and edge test vectors in FORMAT.md, with expectations from model.py.

usage: python gen_vectors.py [--seed S] [--scale K] OUT
"""

import argparse
import random
from fractions import Fraction

from model import Model

ONE = 1 << 18
I64_MIN, I64_MAX = -(1 << 63), (1 << 63) - 1


def rand_raw(rng):
    """Signed int64, log-uniform in magnitude, with the extremes included."""
    r = rng.random()
    if r < 0.02:
        return rng.choice([0, 1, -1, I64_MIN, I64_MAX, I64_MIN + 1, 1 << 32, -(1 << 32)])
    bits = rng.randint(0, 64)
    mag = rng.getrandbits(bits) | (1 << (bits - 1)) if bits else 0
    v = -mag if rng.random() < 0.5 else mag
    return max(I64_MIN, min(I64_MAX, v))


def rand_code(rng, lo, hi, pzero):
    return rng.randint(lo, hi), rng.randint(0, 1), int(rng.random() < pzero)


def round_away(x):
    """Round a Fraction to the nearest integer, with ties away from zero."""
    m = (abs(x) * 2 + 1) // 2
    return -m if x < 0 else m


def generate(seed=1, scale=1):
    rng = random.Random(seed)
    m = Model()
    out = []

    for _ in range(3000 * scale):
        raw = rand_raw(rng)
        out.append(f"log {raw} {' '.join(map(str, m.log(raw)))}")
    for p in range(64):  # every leading-bit position, both signs, near powers of two
        for raw in ((1 << p), (1 << p) - 1, -(1 << p), (1 << p) + (1 << max(0, p - 18))):
            raw = max(I64_MIN, min(I64_MAX, raw))
            out.append(f"log {raw} {' '.join(map(str, m.log(raw)))}")

    for n in range(2000 * scale):
        if n % 4 == 0:
            L, s, z = rand_code(rng, -(1 << 31), (1 << 31) - 1, 0.1)
        else:
            L, s, z = rand_code(rng, -40 * ONE, 33 * ONE, 0.1)
        out.append(f"exp {L} {s} {z} {' '.join(map(str, m.exp_op(L, s, z)))}")
    for I in (-37, -36, -35, -34, -33, -32, 29, 30, 31):  # underflow and overflow edges
        for frac in (0, 1, ONE // 2, ONE - 1):
            for s in (0, 1):
                L = I * ONE + frac
                out.append(f"exp {L} {s} 0 {' '.join(map(str, m.exp_op(L, s, 0)))}")

    for _ in range(1000 * scale):
        a, b = rand_raw(rng), rand_raw(rng)
        out.append(f"add {a} {b} {' '.join(map(str, m.add(a, b)))}")
    for a, b in ((I64_MAX, 1), (I64_MIN, 0), (I64_MIN, -1), (-I64_MAX, -1), (I64_MAX, -I64_MAX), (0, 0)):
        out.append(f"add {a} {b} {' '.join(map(str, m.add(a, b)))}")

    for _ in range(1000 * scale):
        a, k = rand_raw(rng), rng.randint(-128, 127)
        out.append(f"shift {a} {k} {' '.join(map(str, m.shift(a, k)))}")
    for a in (I64_MIN, I64_MAX, 1, -1, 0, 3, -3):
        for k in (-128, -65, -64, -63, -1, 0, 1, 62, 63, 64, 127):
            out.append(f"shift {a} {k} {' '.join(map(str, m.shift(a, k)))}")

    def dot(F, lines, codes):
        out.append(f"dot {F}")
        out.extend(lines)
        out.append(f"end {' '.join(map(str, m.dot(F, codes)))}")

    for n in range(1500 * scale):
        F = rng.randint(101, 127) if n % 50 == 0 else rng.randint(0, 100)
        width = rng.choice([1, 2, 3, rng.randint(1, 32), rng.randint(1, 128)])
        lines, codes = [], []
        if n % 3 == 0:  # linear operands, encoded by the RTL LOG op
            for _ in range(width):
                if rng.random() < 0.5:
                    xa, xb = rand_raw(rng), rand_raw(rng)
                    if rng.random() < 0.1:
                        xa = 0
                    lines.append(f"q {xa} {xb}")
                else:
                    fa, fb = (Fraction(rng.randint(-10**8, 10**8), 10**6) for _ in range(2))
                    xa, xb = round_away(fa * (1 << 32)), round_away(fb * (1 << 32))
                    lines.append(f"f {float(fa):.6f} {float(fb):.6f}")
                codes.append(m.log(xa) + m.log(xb))
        else:  # log codes around a per-dot scale
            c = rng.randint(-40, 20) * ONE
            pz = rng.choice([0.0, 0.15, 0.5, 1.0])
            for _ in range(width):
                a = rand_code(rng, c - 8 * ONE, c + 8 * ONE, pz)
                b = rand_code(rng, -8 * ONE, 8 * ONE, pz)
                lines.append(f"l {a[0]} {a[1]} {a[2]} {b[0]} {b[1]} {b[2]}")
                codes.append(a + b)
        dot(F, lines, codes)
    for F in (0, 32, 33, 100):  # all-zero dots
        dot(F, ["l 5 0 1 7 1 0", "l 0 0 0 0 0 1", "q 0 123"], [(5, 0, 1, 7, 1, 0), (0, 0, 0, 0, 0, 1), m.log(0) + m.log(123)])
    # Exercise every F for which a unit term fits, including cancellation.
    for F in range(63):
        for sign in (0, 1):
            codes = [(0, sign, 0, 0, 0, 0), (0, 1 - sign, 0, 0, 0, 0),
                     (0, 0, 0, 0, sign, 0)]
            dot(F, ["l " + " ".join(map(str, code)) for code in codes], codes)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--scale", type=int, default=1)
    a = ap.parse_args()
    lines = generate(a.seed, a.scale)
    with open(a.out, "w") as fh:
        fh.write("\n".join(lines) + "\n")
    print(f"{sum(1 for ln in lines if not ln.startswith(('l ', 'q ', 'f ', 'dot')))} checked records -> {a.out}")
