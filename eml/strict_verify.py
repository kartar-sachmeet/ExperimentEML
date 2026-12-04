"""High-precision numerical gate for search results.

The seven-probe float check in ``eml.signature`` is a hash, not evidence: at
search scale it accepts underflow artifacts (``exp(-huge) == 0.0`` fakes the
impossible ``exp(a) = 0``) and near-misses around 1e-11.  This gate evaluates
at held-out points, real and complex, in 50-digit arithmetic, and rejects NaN,
non-finite values, and any intermediate ``|exp(a)|`` below ``UNDERFLOW``.

Passing it makes a tree a numerical candidate; Lean remains the proof.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

import mpmath as mp

from eml import exact_eval
from eml.tree import EML, Node

DPS = 50
REL_TOL = mp.mpf("1e-35")
UNDERFLOW = mp.mpf("1e-200")
# Beyond this the identity is numerically meaningless at 50 digits, and
# mpmath would try to materialize exp-towers exactly (MemoryError).
MAX_EXP_ARG = 1e5

# Disjoint from eml.signature.PROBES; includes real points on both sides of 1
# and a point with a negative real part.
HELD_OUT: list[dict[str, mp.mpc]] = [
    {"x": mp.mpc("0.31", "0.77"), "y": mp.mpc("1.9", "0.3")},
    {"x": mp.mpc("2.2", "0"), "y": mp.mpc("0.6", "0")},
    {"x": mp.mpc("0.05", "0"), "y": mp.mpc("30", "0")},
    {"x": mp.mpc("-0.4", "1.3"), "y": mp.mpc("1.3", "1.1")},
    {"x": mp.mpc("0.5", "-2.5"), "y": mp.mpc("-3", "0.2")},
]

MpFn = Callable[[mp.mpc, mp.mpc], mp.mpc]


@dataclass(frozen=True)
class StrictResult:
    ok: bool
    reason: str = ""
    # Per point: 0 = exact, k != 0 = off by exactly 2*pi*i*k (right formula on
    # the wrong branch), None = rejected.  Only filled when every point was
    # evaluable.
    branch_ks: tuple = ()

    @property
    def wrong_branch(self) -> bool:
        """Exact somewhere, off by a nonzero multiple of 2*pi*i elsewhere."""
        ks = self.branch_ks
        return bool(ks) and None not in ks and 0 in ks and any(ks)


class _Reject(Exception):
    pass


def _eval(node: Node, env: dict) -> mp.mpc:
    """Branch-exact 50-digit value (``eml.exact_eval``): the branch of every
    log on the negative real axis is settled by the tree's structure, and a
    tree whose branch cannot be settled is rejected as cut-ambiguous rather
    than resolved by roundoff."""
    try:
        return exact_eval.evaluate(node, env, max_exp=MAX_EXP_ARG, underflow=UNDERFLOW)
    except exact_eval.Ambiguous as exc:
        raise _Reject(f"cut-ambiguous: {exc}") from None
    except OverflowError:
        raise _Reject("exp overflow") from None
    except (exact_eval.EvalReject, ZeroDivisionError) as exc:
        raise _Reject(str(exc)) from None


def _branch_k(got: mp.mpc, want: mp.mpc):
    err = abs(got - want) / (1 + abs(want))
    if err < REL_TOL:  # NaN compares False and falls through
        return 0
    k = (got - want) / (2j * mp.pi)
    if not (mp.isfinite(k.real) and mp.isfinite(k.imag)):
        return None
    n = int(mp.nint(k.real))
    if n != 0 and abs(k - n) < REL_TOL * (1 + abs(want)):
        return n
    return None


def strict_verify(tree: Node, fn: MpFn, points=None) -> StrictResult:
    """``fn(x, y)`` must use mpmath functions so it evaluates at 50 digits."""
    ks = []
    with mp.workdps(DPS):
        for env in points or HELD_OUT:
            try:
                got = _eval(tree, env)
            except _Reject as exc:
                return StrictResult(False, str(exc))
            want = mp.mpc(fn(env["x"], env["y"]))
            ks.append(_branch_k(got, want))
            if ks[-1] is None:
                err = abs(got - want) / (1 + abs(want))
                return StrictResult(False, f"mismatch {mp.nstr(err, 3)}")
    if any(ks):
        return StrictResult(False, "branch", tuple(ks))
    return StrictResult(True, "", tuple(ks))
