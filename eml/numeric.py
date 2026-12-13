"""Exact numerical evaluator for EML trees over the complex numbers.

eml(a, b) = exp(a) - ln(b), using the principal branch of log.
"""
from __future__ import annotations

import cmath
from typing import Mapping

from eml.tree import EML, Leaf, Node

EVALUABLE_LEAVES: set[int] = {0, 1, 2, 3, 8}


def eval_tree(node: Node, env: Mapping[str, complex]) -> complex:
    if isinstance(node, Leaf):
        if node.id == 0:
            return complex(1, 0)
        if node.id == 1:
            return complex(env["x"])
        if node.id == 2:
            return complex(env["y"])
        if node.id == 3:
            return complex(env["z"])
        if node.id == 8:
            return complex(0, 1)
        raise ValueError(
            f"Leaf id {node.id} is a structural marker and is not numerically evaluable"
        )
    lv = eval_tree(node.left, env)
    rv = eval_tree(node.right, env)
    return cmath.exp(lv) - cmath.log(rv)
