"""Experiment 3 driver: build the persistent Gödel-indexed registry."""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

from eml.canonical import serialize
from eml.reference import REFERENCE_SIGNATURES, identify
from eml.registry import Registry, Token
from eml.tree import depth as tree_depth, pretty
from experiments.exp2_depth4_sweep import (
    DEFAULT_LEAVES, DEFAULT_MAX_DEPTH, DEFAULT_MAX_INTERNALS, run,
)


SOURCE_EXPERIMENT = "exp2"
DEFAULT_DB_PATH = Path(__file__).parent.parent / "registry.db"
DEFAULT_SUMMARY_PATH = Path(__file__).parent / "exp3_registry_summary.json"


def build(
    db_path: Path,
    max_depth: int = DEFAULT_MAX_DEPTH,
    max_internals: int | None = DEFAULT_MAX_INTERNALS,
    leaf_symbols: tuple[str, ...] = DEFAULT_LEAVES,
) -> dict:
    t0 = time.perf_counter()
    result = run(
        max_depth=max_depth,
        max_internals=max_internals,
        leaf_symbols=leaf_symbols,
    )
    t1 = time.perf_counter()

    minted: list[Token] = []
    with Registry(db_path) as reg:
        for cls in result["classes"]:
            name = identify(cls.signature)
            tok = reg.mint(cls, name=name, source_experiment=SOURCE_EXPERIMENT)
            minted.append(tok)
        stats = reg.stats()
    t2 = time.perf_counter()

    return {
        "config": result["config"],
        "stats": stats,
        "tokens": minted,
        "missing_references": result["missing"],
        "runtime": {"enumeration_s": t1 - t0, "registry_s": t2 - t1},
        "db_path": str(db_path),
    }


def report(out: dict) -> str:
    s = out["stats"]
    cfg = out["config"]
    rt = out["runtime"]

    lines: list[str] = []
    lines.append("=" * 72)
    lines.append("EML Registry Build")
    lines.append("=" * 72)
    lines.append("")
    lines.append(
        f"Source: depth ≤ {cfg['max_depth']}, ≤{cfg['max_internals']} internals, "
        f"leaves={cfg['leaves']}, source_experiment={SOURCE_EXPERIMENT}"
    )
    lines.append(
        f"Runtime: enumeration {rt['enumeration_s']:.2f}s, "
        f"registry {rt['registry_s']:.2f}s"
    )
    lines.append("")
    lines.append(f"Classes minted:   {s['total']}")
    lines.append(f"Named tokens:     {s['named']}")
    lines.append(f"Unnamed tokens:   {s['unnamed']}")
    lines.append(f"Max token_id:     {s['max_token_id']}")
    lines.append(f"Registry saved:   {out['db_path']}")
    lines.append("")
    lines.append("=" * 72)
    lines.append("Depth distribution")
    lines.append("=" * 72)
    for d, n in sorted(s["by_depth"].items()):
        lines.append(f"  depth {d}: {n:>5} tokens")
    lines.append("")
    lines.append("=" * 72)
    lines.append("Named tokens")
    lines.append("=" * 72)
    named = sorted(
        (t for t in out["tokens"] if t.name is not None),
        key=lambda t: (t.depth, t.token_id),
    )
    lines.append(f"  {'token_id':<14} {'name':<14} {'depth':<6} canonical")
    lines.append(f"  {'-'*12:<14} {'-'*12:<14} {'-'*5:<6} ---------")
    for t in named:
        lines.append(
            f"  {t.token_id:<14} {t.name:<14} {t.depth:<6} {pretty(t.canonical_tree)}"
        )
    lines.append("")
    if out["missing_references"]:
        lines.append("Reference functions not present (unreachable at this depth):")
        for n in out["missing_references"]:
            lines.append(f"  {n}")
        lines.append("")
    return "\n".join(lines)


def to_json(out: dict) -> dict:
    named = [
        {
            "token_id": t.token_id,
            "name": t.name,
            "depth": t.depth,
            "node_count": t.node_count,
            "canonical": pretty(t.canonical_tree),
            "canonical_bytes_hex": serialize(t.canonical_tree).hex(),
        }
        for t in out["tokens"]
        if t.name is not None
    ]
    named.sort(key=lambda d: (d["depth"], d["token_id"]))
    return {
        "config": out["config"],
        "schema_version": 1,
        "stats": out["stats"],
        "named_tokens": named,
        "missing_references": out["missing_references"],
        "runtime": out["runtime"],
        "db_path": out["db_path"],
    }


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--db", default=str(DEFAULT_DB_PATH))
    p.add_argument("--summary", default=str(DEFAULT_SUMMARY_PATH))
    p.add_argument("--max-depth", type=int, default=DEFAULT_MAX_DEPTH)
    p.add_argument("--max-internals", type=int, default=DEFAULT_MAX_INTERNALS)
    p.add_argument("--leaves", nargs="+", default=list(DEFAULT_LEAVES))
    args = p.parse_args()

    out = build(
        db_path=Path(args.db),
        max_depth=args.max_depth,
        max_internals=args.max_internals,
        leaf_symbols=tuple(args.leaves),
    )
    print(report(out))

    Path(args.summary).write_text(json.dumps(to_json(out), indent=2))
    print(f"Summary JSON written to {args.summary}")


if __name__ == "__main__":
    main()
