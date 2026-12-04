"""Hand-coded EML trees for known identities from Odrzywołek (2026).

Operator: eml(a, b) = exp(a) - ln(b), principal branch.
Each identity below is hand-verified by `eval_tree` at multiple probe points.
"""
from __future__ import annotations

import cmath
from typing import Callable

from eml.tree import EML, Leaf, Node, one, var

# ---- Building blocks -------------------------------------------------------

ONE = one()           # constant 1
X = var("x")          # variable x
Y = var("y")          # variable y
Z = var("z")          # variable z


# ---- Identities ------------------------------------------------------------
# Each entry: (human-readable name, EML tree, expected closed-form lambda).
# Probes hit the tree with eval_tree(env) and compare to expected(env).

# exp(x) = eml(x, 1)        — paper, depth 1.
EXP_X: Node = EML(X, ONE)

# e = eml(1, 1)             — paper, depth 1.
E_CONST: Node = EML(ONE, ONE)

# exp(exp(x)) = eml(eml(x, 1), 1)
EXP_EXP_X: Node = EML(EML(X, ONE), ONE)

# 0 = eml(1, eml(eml(1, 1), 1))
#   = exp(1) - ln(exp(e)) = e - e = 0.
ZERO: Node = EML(ONE, EML(EML(ONE, ONE), ONE))

# ln(z) = eml(1, eml(eml(1, z), 1))                 — paper abstract.
LN_X: Node = EML(ONE, EML(EML(ONE, X), ONE))

# exp(x) - 1 = eml(x, eml(1, 1))
#   = exp(x) - ln(e) = exp(x) - 1.
EXP_X_MINUS_1: Node = EML(X, EML(ONE, ONE))

# x = ln(exp(x)) = eml(1, eml(eml(1, eml(x, 1)), 1))    — depth 4.
#   eml(x,1)        = exp(x)
#   eml(1, exp(x))  = e - x
#   eml(e-x, 1)     = exp(e - x)
#   eml(1, exp(e-x))= e - (e - x) = x.
LN_EXP_X: Node = EML(ONE, EML(EML(ONE, EML(X, ONE)), ONE))


IDENTITIES: dict[str, tuple[Node, Callable[[dict[str, complex]], complex]]] = {
    "exp(x)":        (EXP_X,         lambda env: cmath.exp(env["x"])),
    "e":             (E_CONST,       lambda env: complex(cmath.e, 0)),
    "exp(exp(x))":   (EXP_EXP_X,     lambda env: cmath.exp(cmath.exp(env["x"]))),
    "0":             (ZERO,          lambda env: complex(0, 0)),
    "ln(x)":         (LN_X,          lambda env: cmath.log(env["x"])),
    "exp(x) - 1":    (EXP_X_MINUS_1, lambda env: cmath.exp(env["x"]) - 1),
    "ln(exp(x))":    (LN_EXP_X,      lambda env: env["x"]),
}
