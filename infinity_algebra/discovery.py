"""Run eml.tree on one common tail. Certified logarithms travel with leaves."""

import json
import sys
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from algebra import UNDEFINED, UNKNOWN, I, L, Lift, s, t
from operations import value

from eml.tree import EML, fold, leaf, pretty


@dataclass(frozen=True)
class Term:
    expr: object
    witness: object = None


def lifted(z):
    return Term(value(z), z.log())


def environment(a=1, b=0, c=2, sheet=0):
    return {
        0: lifted(Lift()),
        1: Term(L, s.log(L)),
        2: lifted(Lift(a * t + c, b * t**2, sheet)),
        3: lifted(Lift(L)),
        8: Term(I, I * s.pi / 2),
    }


def node(left, right):
    if left is UNDEFINED or right is UNDEFINED:
        return UNDEFINED
    if isinstance(right, Term) and right.expr == 0:
        return UNDEFINED
    if left is UNKNOWN or right is UNKNOWN:
        return UNKNOWN
    if right.witness is None:
        return UNKNOWN
    u = s.exp(left.expr)
    w = right.witness
    if w == 0:
        return Term(u, left.expr)
    v = s.expand_mul(u - w)
    if v == 0:
        return Term(s.S.Zero)
    return Term(v, s.log(v) if v.is_positive is True else None)


def evaluate(tree, env):
    return fold(tree, lambda x: env.get(x.id, UNKNOWN), node)


def trees(n):
    if n == 0:
        yield from map(leaf, "1xyz")
    for i in range(n):
        for a in trees(i):
            for b in trees(n - i - 1):
                yield EML(a, b)


def discover():
    rows = []
    groups = defaultdict(list)
    env = environment()
    for n in range(3):
        for tree in trees(n):
            v = evaluate(tree, env)
            result = str(v.expr if isinstance(v, Term) else v)
            rows.append([pretty(tree), result])
            if isinstance(v, Term):
                groups[result].append(pretty(tree))
    return {"rows": rows, "collisions": {k: v for k, v in groups.items() if len(v) > 1}}


if __name__ == "__main__":
    data = discover()
    Path("discovery.json").write_text(json.dumps(data, indent=2) + "\n")
    print(
        len(data["rows"]),
        len(data["collisions"]),
        sum("UNKNOWN" in v for _, v in data["rows"]),
    )
    print(list(data["collisions"].items())[:4])
