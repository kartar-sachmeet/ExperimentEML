"""Experiment 4 driver: depth-5 (phase 5) or depth-6 (phase 6) memoized
enumeration + registry growth.

Phases are independent and idempotent. Depth-4 tokens carry their Exp 3
token_ids untouched — Gödel encoding is a pure function of canonical
structure, so previously-minted entries hit INSERT OR IGNORE at the
same key.
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

from eml.canonical import serialize
from eml.enumerate_memo import enumerate_memoized
from eml.reference import REFERENCE_ENTRIES, REFERENCE_SIGNATURES, identify
from eml.registry import Registry, Token
from eml.tree import LEAF_IDS, depth as tree_depth, pretty


DEFAULT_LEAVES = ("1", "x", "y")
DEFAULT_DB_PATH = Path(__file__).parent.parent / "registry.db"


def run(
    phase: int,
    db_path: Path,
    leaf_symbols: tuple[str, ...] = DEFAULT_LEAVES,
    max_internals: int | None = None,
    prune_exp_unsafe_left: bool = True,
    max_const_depth: int | None = None,
) -> dict:
    assert phase in (5, 6), f"phase must be 5 or 6, got {phase}"
    leaf_ids = [LEAF_IDS[s] for s in leaf_symbols]

    t0 = time.perf_counter()
    classes, enum_stats = enumerate_memoized(
        max_depth=phase, leaves=leaf_ids, max_internals=max_internals,
        prune_exp_unsafe_left=prune_exp_unsafe_left,
        max_const_depth=max_const_depth,
        verbose=True,
    )
    t_enum = time.perf_counter() - t0

    source = f"exp4_depth{phase}"
    t0 = time.perf_counter()

    with Registry(db_path) as reg:
        existing_ids = {t.token_id for t in reg.all_tokens()}
        existing_named = {t.name for t in reg.all_tokens() if t.name}

        minted_tokens: list[Token] = []
        for cls in classes:
            name = identify(cls.signature)
            tok = reg.mint(cls, name=name, source_experiment=source)
            minted_tokens.append(tok)

        reg_stats = reg.stats()

    t_reg = time.perf_counter() - t0

    new_tokens = [t for t in minted_tokens if t.token_id not in existing_ids]
    new_named = [t for t in new_tokens if t.name is not None]
    previously_unreachable_matches = [
        t for t in new_named if t.name not in existing_named
    ]

    # Unreachable references (still missing).
    matched_names = {t.name for t in minted_tokens if t.name is not None}
    all_ref_names = set(REFERENCE_SIGNATURES.keys())
    still_missing = sorted(all_ref_names - matched_names)

    # Class counts by depth.
    classes_by_depth: dict[int, int] = {}
    for cls in classes:
        d = tree_depth(cls.canonical)
        classes_by_depth[d] = classes_by_depth.get(d, 0) + 1

    return {
        "phase": phase,
        "config": {
            "max_depth": phase,
            "leaves": list(leaf_symbols),
            "max_internals": max_internals,
            "prune_exp_unsafe_left": prune_exp_unsafe_left,
            "max_const_depth": max_const_depth,
        },
        "enumeration_stats": enum_stats,
        "registry_stats": reg_stats,
        "classes_by_depth": classes_by_depth,
        "num_classes_total": len(classes),
        "num_minted_new": len(new_tokens),
        "num_named_new": len(new_named),
        "new_named_tokens": new_named,
        "new_rediscoveries": previously_unreachable_matches,
        "still_missing": still_missing,
        "runtime": {"enumeration_s": t_enum, "registry_s": t_reg},
        "db_path": str(db_path),
    }


def report(out: dict) -> str:
    cfg = out["config"]
    es = out["enumeration_stats"]
    rs = out["registry_stats"]
    rt = out["runtime"]

    cb_total = es["canonical_bytes_cache_hits"] + es["canonical_bytes_cache_misses"]
    sg_total = es["signature_cache_hits"] + es["signature_cache_misses"]
    cb_rate = es["canonical_bytes_cache_hits"] / max(1, cb_total)
    sg_rate = es["signature_cache_hits"] / max(1, sg_total)

    lines: list[str] = []
    lines.append("=" * 72)
    lines.append(f"Experiment 4 — Phase {out['phase']} (depth <= {cfg['max_depth']})")
    lines.append("=" * 72)
    lines.append("")
    lines.append(
        f"Config: leaves={cfg['leaves']}, max_internals={cfg['max_internals']}"
    )
    lines.append(
        f"Runtime: enumerate {rt['enumeration_s']:.2f}s, registry {rt['registry_s']:.2f}s"
    )
    lines.append(
        f"Peak RSS: {es['peak_memory_mb']:.1f} MB"
    )
    lines.append("")
    lines.append("Enumeration:")
    lines.append(f"  Total classes:          {out['num_classes_total']}")
    for d in sorted(out["classes_by_depth"]):
        lines.append(f"    depth {d}: {out['classes_by_depth'][d]:>8}")
    lines.append("")
    lines.append("Memoization:")
    lines.append(f"  Unique subtrees by depth: {es['unique_subtrees_per_depth']}")
    lines.append(
        f"  canonical_bytes cache: {es['canonical_bytes_cache_hits']} hits / "
        f"{es['canonical_bytes_cache_misses']} misses  ({cb_rate * 100:.1f}%)"
    )
    lines.append(
        f"  signature cache:        {es['signature_cache_hits']} hits / "
        f"{es['signature_cache_misses']} misses  ({sg_rate * 100:.1f}%)"
    )
    lines.append("")
    lines.append("Registry:")
    lines.append(f"  Total tokens:            {rs['total']}")
    lines.append(f"  Named:                   {rs['named']}")
    lines.append(f"  Unnamed:                 {rs['unnamed']}")
    lines.append(f"  Max token_id:            {rs['max_token_id']}")
    lines.append(f"  token_id < 2**63:        {rs['max_token_id'] < (1 << 63)}")
    lines.append(f"  Newly minted this phase: {out['num_minted_new']}")
    lines.append(f"  Newly named this phase:  {out['num_named_new']}")
    lines.append("")
    lines.append("By depth:")
    for d, n in sorted(rs["by_depth"].items()):
        lines.append(f"  depth {d}: {n:>6}")
    lines.append("")

    if out["new_rediscoveries"]:
        lines.append("=" * 72)
        lines.append(
            f"New rediscoveries at phase {out['phase']} "
            f"({len(out['new_rediscoveries'])})"
        )
        lines.append("=" * 72)
        for t in sorted(out["new_rediscoveries"], key=lambda t: (t.depth, t.name or "")):
            lines.append(
                f"  {t.name:<14} token_id={t.token_id:<14} "
                f"depth={t.depth} canonical={pretty(t.canonical_tree)}"
            )
        lines.append("")
    else:
        lines.append("No new named rediscoveries at this phase.")
        lines.append("")

    if out["still_missing"]:
        lines.append("Still unreached reference functions:")
        for n in out["still_missing"]:
            note = REFERENCE_ENTRIES[n].notes or ""
            est = REFERENCE_ENTRIES[n].depth_estimate
            est_txt = f"depth={est}" if est is not None else "depth=?"
            lines.append(f"  {n:<14} {est_txt:<10} {note}")
        lines.append("")

    return "\n".join(lines)


def to_json(out: dict) -> dict:
    def tok_dict(t: Token) -> dict:
        return {
            "token_id": t.token_id,
            "name": t.name,
            "depth": t.depth,
            "node_count": t.node_count,
            "class_size": t.class_size,
            "canonical": pretty(t.canonical_tree),
            "canonical_bytes_hex": serialize(t.canonical_tree).hex(),
        }

    return {
        "phase": out["phase"],
        "config": out["config"],
        "enumeration_stats": out["enumeration_stats"],
        "registry_stats": out["registry_stats"],
        "classes_by_depth": out["classes_by_depth"],
        "num_classes_total": out["num_classes_total"],
        "num_minted_new": out["num_minted_new"],
        "num_named_new": out["num_named_new"],
        "new_rediscoveries": [tok_dict(t) for t in out["new_rediscoveries"]],
        "new_named_tokens": [tok_dict(t) for t in out["new_named_tokens"]],
        "still_missing": out["still_missing"],
        "runtime": out["runtime"],
        "db_path": out["db_path"],
    }


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--phase", type=int, required=True, choices=[5, 6])
    p.add_argument("--db", default=str(DEFAULT_DB_PATH))
    p.add_argument("--leaves", nargs="+", default=list(DEFAULT_LEAVES))
    p.add_argument("--max-internals", type=int, default=None)
    p.add_argument(
        "--no-prune-exp-unsafe-left",
        dest="prune_exp_unsafe_left",
        action="store_false",
        help="disable the exact exp-unsafe left-child skip (on by default)",
    )
    p.add_argument(
        "--max-const-depth",
        type=int,
        default=None,
        help="drop variable-free towers deeper than this (memory governor)",
    )
    p.add_argument("--summary", default=None)
    args = p.parse_args()

    out = run(
        phase=args.phase,
        db_path=Path(args.db),
        leaf_symbols=tuple(args.leaves),
        max_internals=args.max_internals,
        prune_exp_unsafe_left=args.prune_exp_unsafe_left,
        max_const_depth=args.max_const_depth,
    )
    print(report(out))

    summary_path = (
        Path(args.summary)
        if args.summary
        else Path(__file__).parent / f"exp4_phase{args.phase}_summary.json"
    )
    summary_path.write_text(json.dumps(to_json(out), indent=2))
    print(f"Summary JSON written to {summary_path}")


if __name__ == "__main__":
    main()
