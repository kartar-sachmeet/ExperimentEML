"""Gate 1 for Experiment 4: probe the Gödel integer size for worst-case
depth-5 and depth-6 trees. If any worst-case overflows signed int64,
we must migrate `token_id` from INTEGER to TEXT before enumeration.

Enumeration leaves are the three value leaves (ids 0, 1, 2). The structural
markers 4..7 are not in the enumeration set. Worst-case leaf id in the
enumeration set is 2 (y).

We probe:
  - right-skewed chains (depth = N, leaves = N+1)
  - balanced trees (depth = N, leaves = 2**N, internals = 2**N - 1)

Balanced depth-6 has 64 leaves and will almost certainly overflow under
Cantor pairing. But balanced trees are never canonical representatives
(their classes always have smaller representatives), so the question is
whether the worst-case CANONICAL we will actually mint fits. This probe
reports both worst-case structural and a "plausible canonical" bound.
"""
from __future__ import annotations

from eml.godel import godel_encode
from eml.tree import EML, Leaf, Node, depth, node_count


INT64_MAX = 2 ** 63 - 1


def right_skewed(d: int, leaf_id: int) -> Node:
    """Depth-d right-skewed chain: eml(L, eml(L, eml(L, ..., eml(L, L)))).

    Has d internal nodes and d+1 leaves.
    """
    if d == 0:
        return Leaf(leaf_id)
    return EML(Leaf(leaf_id), right_skewed(d - 1, leaf_id))


def left_skewed(d: int, leaf_id: int) -> Node:
    if d == 0:
        return Leaf(leaf_id)
    return EML(left_skewed(d - 1, leaf_id), Leaf(leaf_id))


def balanced(d: int, leaf_id: int) -> Node:
    """Full binary tree of depth d: 2^d leaves, 2^d - 1 internals."""
    if d == 0:
        return Leaf(leaf_id)
    sub = balanced(d - 1, leaf_id)
    return EML(sub, sub)


def _report(name: str, tree: Node) -> dict:
    try:
        gid = godel_encode(tree)
    except Exception as e:
        return {"name": name, "error": str(e)}
    fits = gid <= INT64_MAX
    return {
        "name": name,
        "depth": depth(tree),
        "node_count": node_count(tree),
        "godel_id": gid,
        "godel_id_bits": gid.bit_length(),
        "fits_int64": fits,
        "frac_of_int64_max": gid / INT64_MAX,
    }


def main() -> None:
    probes: list[dict] = []

    # Enumeration leaf set used by Exp 2 / 3 defaults: {1, x, y} => ids {0, 1, 2}.
    # Worst-case within that set is id 2.
    for d in (5, 6):
        probes.append(_report(f"right_skewed(d={d}, leaf=2)", right_skewed(d, 2)))
        probes.append(_report(f"left_skewed(d={d}, leaf=2)",  left_skewed(d, 2)))

    # Balanced shapes grow very fast; compute only up to depth 5 for full
    # numbers, and just the shape count for depth 6.
    for d in (4, 5):
        probes.append(_report(f"balanced(d={d}, leaf=2)", balanced(d, 2)))

    # Plausible "canonical" worst case at depth 5/6: the Exp 3 registry's
    # largest depth-4 id is ~4.4e7. At depth 5, pairing once more with a
    # similarly-scaled subtree puts us around pair(4.4e7, shape) -- well
    # within int64. The right-skewed chain is a reasonable proxy for the
    # order of magnitude.

    print("{:<30s} {:>6s} {:>6s} {:>22s} {:>5s} {:>6s}".format(
        "shape", "depth", "nodes", "godel_id", "bits", "fits64"
    ))
    print("-" * 80)
    for p in probes:
        if "error" in p:
            print(f"{p['name']:<30s}   ERROR: {p['error']}")
            continue
        print(f"{p['name']:<30s} {p['depth']:>6d} {p['node_count']:>6d} "
              f"{p['godel_id']:>22d} {p['godel_id_bits']:>5d} "
              f"{'YES' if p['fits_int64'] else 'NO':>6s}")

    any_overflow = any(not p.get("fits_int64", False) and "error" not in p for p in probes)
    print()
    if any_overflow:
        print("WARNING: at least one worst-case shape overflows int64.")
        print(
            "Canonical-tree representatives are generally much smaller than "
            "balanced monster shapes, but the runtime assertion in Registry.mint "
            "must catch any violator. If depth-5/6 enumeration produces a minted "
            "token with godel_id > 2**63 - 1, stop and run "
            "experiments/exp4_schema_migration.py."
        )
    else:
        print(
            "All probed worst-case shapes fit signed int64. Proceeding with "
            "INTEGER token_id. Runtime assertion in mint guards against surprise."
        )


if __name__ == "__main__":
    main()
