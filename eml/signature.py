"""Schanuel-style probe evaluator: turn an EML tree into a hashable signature.

We rely on the empirical proxy for Schanuel's conjecture: two EML trees that
agree on a handful of algebraically independent transcendental probe points
are overwhelmingly likely to be the same elementary function.
"""
from __future__ import annotations

import cmath
import math
from typing import Tuple

from eml.numeric import eval_tree
from eml.tree import Node

# Algebraically independent (or numerically incommensurate) constants.
EULER_MASCHERONI = 0.5772156649015329
GLAISHER_KINKELIN = 1.2824271291006226
OMEGA = 0.5671432904097838  # Omega constant, Ω*exp(Ω) = 1

# All probes have non-trivial imaginary parts AND |y| > 0.5, keeping us off
# the principal branch cut of ln (the negative real axis).
PROBES: list[dict[str, complex]] = [
    {"x": complex(EULER_MASCHERONI,  0.3),  "y": complex(GLAISHER_KINKELIN, 0.7),  "z": complex(1.3,               0.6)},
    {"x": complex(OMEGA,             1.1),  "y": complex(1.4,               0.2),  "z": complex(0.7,              -0.9)},
    {"x": complex(0.4,               0.9),  "y": complex(1.6,               0.5),  "z": complex(-0.8,              1.2)},
    {"x": complex(1.7,               0.5),  "y": complex(0.8,               1.3),  "z": complex(1.9,              -0.4)},
    {"x": complex(-0.6,              0.8),  "y": complex(2.1,               0.4),  "z": complex(0.5,               1.5)},
    {"x": complex(0.2,              -0.7),  "y": complex(1.1,              -0.6),  "z": complex(-1.3,             -0.5)},
    {"x": complex(-1.1,              0.4),  "y": complex(0.9,               1.0),  "z": complex(1.5,               0.8)},
]

ROUND_DIGITS = 12

Signature = Tuple[Tuple[float, float], ...]


def _round(z: complex) -> tuple[float, float]:
    return (round(z.real, ROUND_DIGITS), round(z.imag, ROUND_DIGITS))


def _is_finite(z: complex) -> bool:
    return math.isfinite(z.real) and math.isfinite(z.imag)


def signature(tree: Node) -> Signature | None:
    """Evaluate `tree` at every probe and return a rounded, hashable signature.

    Returns None if any probe yields a non-finite value (overflow, branch-cut
    NaN, etc.). Such trees are excluded from clustering.
    """
    out: list[tuple[float, float]] = []
    for env in PROBES:
        try:
            val = eval_tree(tree, env)
        except (OverflowError, ValueError):
            return None
        if not _is_finite(val):
            return None
        out.append(_round(val))
    return tuple(out)


def signature_of_callable(fn) -> Signature | None:
    """Compute a signature directly from a Python callable (env -> complex)."""
    out: list[tuple[float, float]] = []
    for env in PROBES:
        try:
            val = complex(fn(env))
        except (OverflowError, ValueError, ZeroDivisionError):
            return None
        if not _is_finite(val):
            return None
        out.append(_round(val))
    return tuple(out)
