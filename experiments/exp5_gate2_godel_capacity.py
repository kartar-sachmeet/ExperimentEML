"""Gate 2: do plausible Exp 5 construction shapes (depth 7-12) keep
token_id < 2**63?  If any overflow, write+run exp5_schema_migration.py
(TEXT token_id) before minting.
"""
from __future__ import annotations

from eml.godel import godel_encode
from eml.tree import EML, Leaf, Node

LIMIT = (1 << 63) - 1


def right_skewed(d: int, leaf: int = 2) -> Node:
    node = Leaf(leaf)
    for _ in range(d):
        node = EML(Leaf(leaf), node)
    return node


def left_skewed(d: int, leaf: int = 2) -> Node:
    node = Leaf(leaf)
    for _ in range(d):
        node = EML(node, Leaf(leaf))
    return node


def balanced(d: int, leaf: int = 2) -> Node:
    if d == 0:
        return Leaf(leaf)
    sub = balanced(d - 1, leaf)
    return EML(sub, sub)


def main() -> None:
    any_overflow = False
    print(f"{'shape':28}{'depth':>6}{'godel_id_bits':>16}{'fits64':>8}")
    print("-" * 60)
    for d in range(7, 13):
        for name, fn in (("right_skewed", right_skewed),
                         ("left_skewed", left_skewed),
                         ("balanced", balanced)):
            g = godel_encode(fn(d))
            fits = g <= LIMIT
            any_overflow |= not fits
            print(f"{name+f'(d={d})':28}{d:>6}{g.bit_length():>16}{('YES' if fits else 'NO'):>8}")
    print()
    if any_overflow:
        print("OVERFLOW: write+run experiments/exp5_schema_migration.py (TEXT token_id) before minting.")
    else:
        print("All depth 7-12 shapes fit signed int64; keep token_id INTEGER.")


if __name__ == "__main__":
    main()
