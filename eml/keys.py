"""Dedup keys for complex value vectors: relative grid + strong 64-bit mixing.

Two failure modes seen in Exp 7 motivate this module:

* An absolute grid (1e-7, 1e-8) merges genuinely different values.  Real
  constants crowd onto a line, so near-coincidences are common: -log 2 was
  folded into the 9-internal impostor -0.6931471762..., and exp-tower
  functions that differ by 1e-12 at every probe were merged.
* FNV-style ``(h ^ v) * prime`` folding collides structurally: ``e - e^e`` and
  ``e^e - e`` received the same key.

Keys here quantize each real and imaginary part to ``bits`` mantissa bits
relative to its own magnitude (values below ``tiny`` share one absolute
grid), then combine the integers with the splitmix64 finalizer.  A fine grid
can split equal values computed with large float error, which costs memory
only; a 64-bit collision among N keys has probability ~N^2 / 2^65.
"""
from __future__ import annotations

import numpy as np

_C1 = np.uint64(0xBF58476D1CE4E5B9)
_C2 = np.uint64(0x94D049BB133111EB)
_GOLD = np.uint64(0x9E3779B97F4A7C15)


def mix64(x: np.ndarray) -> np.ndarray:
    """splitmix64 finalizer on uint64 arrays."""
    with np.errstate(over="ignore"):
        x = (x ^ (x >> np.uint64(30))) * _C1
        x = (x ^ (x >> np.uint64(27))) * _C2
        return x ^ (x >> np.uint64(31))


def value_keys(v: np.ndarray, bits: int = 40, tiny: float = 1e-12) -> np.ndarray:
    """(N,) or (N, P) complex -> (N,) int64 keys.

    Both parts of each entry are quantized on the grid of that entry's own
    magnitude, so roundoff in a negligible imaginary part does not split.
    """
    v = np.asarray(v)
    if v.ndim == 1:
        v = v[:, None]
    h = np.full(len(v), np.uint64(0x2545F4914F6CDD1D), dtype=np.uint64)
    with np.errstate(over="ignore", invalid="ignore"):
        for p in range(v.shape[1]):
            z = v[:, p]
            e = np.floor(np.log2(np.maximum(np.maximum(np.abs(z.real), np.abs(z.imag)), tiny)))
            step = np.exp2(e - bits)
            qr = np.round(z.real / step).astype(np.int64).view(np.uint64)
            qi = np.round(z.imag / step).astype(np.int64).view(np.uint64)
            qe = e.astype(np.int64).view(np.uint64)
            h = mix64(h ^ mix64(qr + _GOLD))
            h = mix64(h ^ mix64(qi + _C2))
            h = mix64(h ^ mix64(qe + _C1))
    return h.view(np.int64)
