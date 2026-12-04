"""Hand-curated library of known elementary functions.

Each entry computes the named function directly in Python — NOT via a guessed
EML tree. Signatures are computed from those Python lambdas at the Exp 2
probe points, so the reference library is independent of the enumerator.

For each new entry introduced in Experiment 4, Gate 2 required:
  - a hand-constructed EML tree from known identities,
  - numerical verification at probe points,
  - recording the actual tree depth.

When a hand construction wasn't obvious within a reasonable effort, the entry
is kept with depth_estimate = None and is treated as "not expected at depth
≤ 6" — a negative-control signal rather than a rediscovery target.
"""
from __future__ import annotations

import cmath
from dataclasses import dataclass
from typing import Callable

from eml.signature import Signature, signature_of_callable

Env = dict[str, complex]


@dataclass(frozen=True)
class ReferenceEntry:
    name: str
    fn: Callable[[Env], complex]
    # Verified minimum tree depth, or None if no hand construction is known.
    depth_estimate: int | None
    notes: str = ""


# --- Original entries (Experiments 1–3) ------------------------------------
# These depths match the canonicals the Exp 3 registry minted.
_ORIGINALS: list[ReferenceEntry] = [
    ReferenceEntry("1",           lambda e: complex(1, 0),                 0),
    ReferenceEntry("x",           lambda e: e["x"],                        0),
    ReferenceEntry("y",           lambda e: e["y"],                        0),
    ReferenceEntry("e",           lambda e: complex(cmath.e, 0),           1),
    ReferenceEntry("0",           lambda e: complex(0, 0),                 3),
    ReferenceEntry("exp(x)",      lambda e: cmath.exp(e["x"]),             1),
    ReferenceEntry("exp(y)",      lambda e: cmath.exp(e["y"]),             1),
    ReferenceEntry("ln(x)",       lambda e: cmath.log(e["x"]),             3),
    ReferenceEntry("ln(y)",       lambda e: cmath.log(e["y"]),             3),
    ReferenceEntry("exp(exp(x))", lambda e: cmath.exp(cmath.exp(e["x"])),  2),
    ReferenceEntry("exp(x)-1",    lambda e: cmath.exp(e["x"]) - 1,         2),
    # Kept as negative controls — paper depth >> 6.
    ReferenceEntry("-x",          lambda e: -e["x"],                       None,
                   notes="paper RPN K=17; no hand construction at depth ≤ 6 found"),
    ReferenceEntry("x+y",         lambda e: e["x"] + e["y"],               None,
                   notes="paper RPN K=27"),
    ReferenceEntry("x*y",         lambda e: e["x"] * e["y"],               None,
                   notes="paper RPN K=41"),
]

# --- Experiment 4 new entries (Gate 2) -------------------------------------
# Each comment records hand-construction attempt and calibration outcome.
_EXP4_NEW: list[ReferenceEntry] = [
    # x_minus_1: x - 1
    #   Constructed: EML(LN_X, E_CONST) = eml(ln(x), e)
    #     exp(ln(x)) - ln(e) = x - 1.
    #   Verified depth: 4 (outer EML over depth-3 LN_X and depth-1 E).
    #   Numerically verified at PROBES: YES (err ≤ 2e-16).
    ReferenceEntry("x_minus_1",   lambda e: e["x"] - 1,                    4),

    # ln_ln_x: ln(ln(x))
    #   Constructed: substitute x -> LN_X inside LN_X, i.e.
    #     eml(1, eml(eml(1, LN_X), 1))
    #   Verified depth: 6 (template depth 3 + inner LN_X depth 3).
    #   Numerically verified at PROBES: YES (err ≤ 3e-16).
    ReferenceEntry("ln_ln_x",     lambda e: cmath.log(cmath.log(e["x"])),  6),

    # neg_x: -x
    #   No obvious construction at depth ≤ 6. `exp(a) - ln(b) = -x` requires
    #   either exp(a)=0 (impossible over ℂ) or access to a subtraction
    #   primitive we don't yet have. Paper reports RPN K=17, suggesting deep
    #   composition. Blind enumeration at depth 6 *might* surprise us.
    ReferenceEntry("neg_x",       lambda e: -e["x"],                       None,
                   notes="Gate 2: no hand construction ≤ 6 found"),

    # inv_x: 1/x = exp(-ln(x))
    #   Would need -ln(x); same barrier as neg_x.
    ReferenceEntry("inv_x",       lambda e: 1 / e["x"],                    None,
                   notes="Gate 2: needs -ln(x), same barrier as neg_x"),

    # x_plus_1: x + 1
    #   eml(a, b) = x + 1 requires (exp(a), ln(b)) pair reducible to
    #   (x+1, 0), (ln(x+1), 0) — circular without x+1 primitive.
    ReferenceEntry("x_plus_1",    lambda e: e["x"] + 1,                    None,
                   notes="Gate 2: no hand construction ≤ 6 found"),

    # x_squared: x^2 = exp(2 ln(x))
    #   Needs 2·ln(x), i.e. doubling / addition. Not available at depth ≤ 6
    #   via known identities.
    ReferenceEntry("x_squared",   lambda e: e["x"] ** 2,                   None,
                   notes="Gate 2: needs 2·ln(x) or multiplication"),

    # sqrt_x: x^(1/2) = exp(0.5 ln(x))
    #   Same barrier as x_squared.
    ReferenceEntry("sqrt_x",      lambda e: e["x"] ** 0.5,                 None,
                   notes="Gate 2: needs 0.5·ln(x)"),

    # exp_neg_x: exp(-x)
    #   Requires -x (see neg_x).
    ReferenceEntry("exp_neg_x",   lambda e: cmath.exp(-e["x"]),            None,
                   notes="Gate 2: needs -x"),

    # sinh_x / cosh_x: both require exp(-x) and addition; double barrier.
    ReferenceEntry("sinh_x",      lambda e: cmath.sinh(e["x"]),            None,
                   notes="Gate 2: needs exp(-x) and addition (stretch target)"),
    ReferenceEntry("cosh_x",      lambda e: cmath.cosh(e["x"]),            None,
                   notes="Gate 2: needs exp(-x) and addition (stretch target)"),

    # Trigonometric negative controls — paper requires complex-domain
    # bootstrapping well beyond depth 6.
    ReferenceEntry("sin_x",       lambda e: cmath.sin(e["x"]),             None,
                   notes="depth > 6 per paper"),
    ReferenceEntry("cos_x",       lambda e: cmath.cos(e["x"]),             None,
                   notes="depth > 6 per paper"),
]

REFERENCE_ENTRIES: dict[str, ReferenceEntry] = {
    e.name: e for e in _ORIGINALS + _EXP4_NEW
}

REFERENCE_FUNCTIONS: dict[str, Callable[[Env], complex]] = {
    name: e.fn for name, e in REFERENCE_ENTRIES.items()
}

REFERENCE_SIGNATURES: dict[str, Signature] = {}
for _name, _entry in REFERENCE_ENTRIES.items():
    _sig = signature_of_callable(_entry.fn)
    if _sig is not None:
        REFERENCE_SIGNATURES[_name] = _sig


def identify(sig: Signature) -> str | None:
    """Return the name of the reference function whose signature matches `sig`,
    else None. Exact match at the rounded-12-digit grid."""
    for name, ref_sig in REFERENCE_SIGNATURES.items():
        if ref_sig == sig:
            return name
    return None
