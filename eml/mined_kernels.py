"""Frozen, source-attributed expressions for the Layer 2 inverse search."""

from __future__ import annotations

from dataclasses import dataclass

from eml.canonical import deserialize, serialize
from eml.macros import expand
from eml.math_ir import ScalarExpr
from eml.tree import LEAF_SYMBOLS, fold


@dataclass(frozen=True)
class Kernel:
    tree_hex: str
    models: tuple[str, ...]
    families: tuple[str, ...]

    def expression(self):
        return fold(
            deserialize(bytes.fromhex(self.tree_hex)),
            lambda t: (
                ScalarExpr.one() if t.id == 0 else ScalarExpr.var(LEAF_SYMBOLS[t.id])
            ),
            ScalarExpr.eml,
        )


def mine_for_search(report, *, source_families, heldout_families, limit=32):
    """Select shared internal gates from a training-only CommonalityReport.

    Families are caller-supplied ancestry labels. Reject a mixed report before
    looking at its rankings, since support and order already depend on all roots.
    """
    if type(limit) is not int or limit < 0:
        raise ValueError("Expected a nonnegative kernel limit")
    names = {m.name for m in report.catalog}
    if isinstance(heldout_families, str):
        raise TypeError("Pass a collection of held-out family labels")
    held = set(heldout_families)
    training = set(source_families.values())
    if (
        set(source_families) != names
        or not held
        or not all(isinstance(s, str) and s.strip() for s in held | training)
    ):
        raise ValueError(
            "Supply every source family and a nonempty held-out family set"
        )
    if held & (training | names):
        raise ValueError("Held-out family or model in mining catalog")
    roots = {serialize(expand(t)).hex() for m in report.catalog for t in m.trees}
    selected = []
    for record in report.ranked_kernels():
        if len(selected) >= limit:
            break
        code = record["tree_hex"]
        models = tuple(sorted(record["model_names"]))
        families = tuple(sorted({source_families[m] for m in models}))
        if len(families) < 2 or code in roots or len(code) > 254:
            continue
        symbols = set(bytes.fromhex(code)) - {0, 255}
        if symbols and symbols <= {1, 2, 3}:
            selected.append(Kernel(code, models, families))
    return tuple(selected)
