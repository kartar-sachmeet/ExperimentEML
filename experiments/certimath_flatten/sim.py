"""Untrusted numpy bit-parallel AIGER simulator (pre-checks and measurements only; not in the TCB)."""
from __future__ import annotations

from pathlib import Path

import numpy as np


def read_aag(path: Path):
    """Return (ni, outs, [(b, c), ...]) for a combinational, topologically numbered ASCII AIGER file."""
    ls = Path(path).read_text().split("\n")
    m, ni, nl, no, na = map(int, ls[0].split()[1:])
    assert nl == 0 and m == ni + na
    outs = [int(s) for s in ls[1 + ni:1 + ni + no]]
    gates = []
    for i, s in enumerate(ls[1 + ni + no:1 + ni + no + na]):
        a, b, c = map(int, s.split())
        assert a == 2 * (ni + 1 + i) and b < a and c < a
        gates.append((b, c))
    return ni, outs, gates


def eval_words(ni: int, outs, gates, xs: np.ndarray) -> np.ndarray:
    """Evaluate every input word in `xs` (uint64, ni <= 64)."""
    n = len(xs)
    vals = [np.zeros((n + 7) // 8, np.uint8)]
    for j in range(ni):
        vals.append(np.packbits(((xs >> np.uint64(j)) & np.uint64(1)).astype(np.uint8), bitorder="little"))

    def lit(l):
        return ~vals[l >> 1] if l & 1 else vals[l >> 1]

    for b, c in gates:
        vals.append(lit(b) & lit(c))
    y = np.zeros(n, np.uint64)
    for k, o in enumerate(outs):
        y |= np.unpackbits(lit(o), bitorder="little")[:n].astype(np.uint64) << np.uint64(k)
    return y


def exhaustive(path: Path, chunk: int = 20) -> np.ndarray:
    ni, outs, gates = read_aag(path)
    out = []
    step = 1 << min(chunk, ni)
    for lo in range(0, 1 << ni, step):
        out.append(eval_words(ni, outs, gates, np.arange(lo, lo + step, dtype=np.uint64)))
    return np.concatenate(out)
