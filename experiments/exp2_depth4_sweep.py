"""Experiment 2 driver: enumerate -> signature -> cluster -> identify.

Default sweep: max_depth=4, max_internals=4, leaves={1, x, y}.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from eml.cluster import EquivalenceClass, cluster_trees
from eml.enumerate import enumerate_trees
from eml.reference import REFERENCE_SIGNATURES, identify
from eml.tree import LEAF_IDS, depth, internal_count, node_count, pretty


DEFAULT_MAX_DEPTH = 4
DEFAULT_MAX_INTERNALS = 4
DEFAULT_LEAVES = ("1", "x", "y")


def run(
    max_depth: int = DEFAULT_MAX_DEPTH,
    max_internals: int | None = DEFAULT_MAX_INTERNALS,
    leaf_symbols: tuple[str, ...] = DEFAULT_LEAVES,
) -> dict:
    leaf_ids = [LEAF_IDS[s] for s in leaf_symbols]

    trees = list(enumerate_trees(max_depth, leaf_ids, max_internals))
    classes, excluded = cluster_trees(trees)

    matches: list[tuple[str, EquivalenceClass]] = []
    for cls in classes:
        name = identify(cls.signature)
        if name is not None:
            matches.append((name, cls))

    matched_names = {name for name, _ in matches}
    missing = [n for n in REFERENCE_SIGNATURES if n not in matched_names]

    return {
        "config": {
            "max_depth": max_depth,
            "max_internals": max_internals,
            "leaves": list(leaf_symbols),
        },
        "trees": trees,
        "classes": classes,
        "excluded": excluded,
        "matches": matches,
        "missing": missing,
    }


def _fmt_class(cls: EquivalenceClass) -> str:
    c = cls.canonical
    return (
        f"depth={depth(c)} internals={internal_count(c)} "
        f"size={cls.size:<5} canonical={pretty(c)}"
    )


def report(result: dict) -> str:
    cfg = result["config"]
    trees = result["trees"]
    classes = result["classes"]
    excluded = result["excluded"]
    matches = result["matches"]
    missing = result["missing"]

    sizes = [c.size for c in classes]
    largest = max(sizes) if sizes else 0
    singletons = sum(1 for s in sizes if s == 1)

    lines: list[str] = []
    lines.append("=" * 72)
    lines.append(
        f"EML Enumeration & Clustering — depth ≤ {cfg['max_depth']}, "
        f"≤{cfg['max_internals']} internals, leaves={cfg['leaves']}"
    )
    lines.append("=" * 72)
    lines.append("")
    lines.append("Enumeration:")
    lines.append(f"  Total trees:           {len(trees)}")
    lines.append(f"  Valid signatures:      {len(trees) - excluded}")
    lines.append(f"  Excluded (inf/nan):    {excluded}")
    lines.append("")
    lines.append("Clustering:")
    lines.append(f"  Distinct classes:      {len(classes)}")
    lines.append(f"  Largest class size:    {largest}")
    lines.append(f"  Singleton classes:     {singletons}")
    lines.append("")
    lines.append("Reference matching:")
    lines.append(
        f"  {len(matches)} / {len(REFERENCE_SIGNATURES)} reference "
        f"functions rediscovered"
    )
    lines.append(f"  {len(classes) - len(matches)} unmatched classes")
    lines.append("")
    lines.append("=" * 72)
    lines.append("Named matches")
    lines.append("=" * 72)
    matches_sorted = sorted(matches, key=lambda nc: (depth(nc[1].canonical), nc[0]))
    for name, cls in matches_sorted:
        lines.append(f"  {name:<14} {_fmt_class(cls)}")
    lines.append("")
    if missing:
        lines.append("=" * 72)
        lines.append("Reference functions NOT rediscovered")
        lines.append("=" * 72)
        for n in missing:
            lines.append(f"  {n}")
        lines.append("")
    return "\n".join(lines)


def to_json(result: dict) -> dict:
    return {
        "config": result["config"],
        "stats": {
            "total_trees": len(result["trees"]),
            "excluded": result["excluded"],
            "num_classes": len(result["classes"]),
            "num_matches": len(result["matches"]),
            "num_missing": len(result["missing"]),
        },
        "matches": [
            {
                "name": name,
                "canonical": pretty(cls.canonical),
                "depth": depth(cls.canonical),
                "internals": internal_count(cls.canonical),
                "class_size": cls.size,
            }
            for name, cls in sorted(
                result["matches"], key=lambda nc: (depth(nc[1].canonical), nc[0])
            )
        ],
        "missing": result["missing"],
        "largest_classes": [
            {
                "size": cls.size,
                "canonical": pretty(cls.canonical),
                "depth": depth(cls.canonical),
            }
            for cls in result["classes"][:10]
        ],
    }


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--max-depth", type=int, default=DEFAULT_MAX_DEPTH)
    p.add_argument("--max-internals", type=int, default=DEFAULT_MAX_INTERNALS)
    p.add_argument(
        "--leaves",
        nargs="+",
        default=list(DEFAULT_LEAVES),
        help="leaf symbols, e.g. 1 x y",
    )
    p.add_argument(
        "--out",
        default=str(Path(__file__).parent / "exp2_results.json"),
    )
    args = p.parse_args()

    result = run(
        max_depth=args.max_depth,
        max_internals=args.max_internals,
        leaf_symbols=tuple(args.leaves),
    )
    print(report(result))

    out_path = Path(args.out)
    out_path.write_text(json.dumps(to_json(result), indent=2))
    print(f"JSON written to {out_path}")


if __name__ == "__main__":
    main()
