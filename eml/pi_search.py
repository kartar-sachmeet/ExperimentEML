"""Search constant-only EML trees for a principal-log imaginary component near pi.

The search never uses pi to generate, rank, or select trees.  It first finds
the lowest-complexity finite negative real constant, then examines ``eml(1,t)``
and compares its imaginary component with pi as a post-search reference.
"""
from __future__ import annotations

import argparse
import cmath
from datetime import datetime, timezone
import json
import math
from pathlib import Path

from eml.canonical import deserialize, serialize
from eml.dashboard import DashboardService
from eml.numeric import eval_tree
from eml.tree import EML, Leaf, Node, depth, node_count, pretty


def _is_constant(tree: Node) -> bool:
    if isinstance(tree, Leaf):
        return tree.id == 0
    return _is_constant(tree.left) and _is_constant(tree.right)


def _value(tree: Node) -> complex | None:
    try:
        value = eval_tree(tree, {})
        return value if math.isfinite(value.real) and math.isfinite(value.imag) else None
    except (ValueError, OverflowError, ZeroDivisionError):
        return None


def discover(records: dict[str, list[dict]], *, budget: int = 250,
             max_depth: int = 5, max_nodes: int = 17,
             real_tolerance: float = 1e-10) -> tuple[dict, dict]:
    """Grow a bounded constant-only closure from verified proof trees.

    Each round combines retained trees with the EML constructor and keeps the
    smallest finite outputs.  Numerical values only filter non-finite trees;
    pi is absent from search decisions.
    """
    if budget < 1 or max_depth < 1 or max_nodes < 1 or real_tolerance <= 0:
        raise ValueError("budget, depth, node limits and tolerance must be positive")
    pool: dict[bytes, Node] = {}
    for tree_hex in sorted(records):
        try:
            tree = deserialize(bytes.fromhex(tree_hex))
        except (ValueError, RecursionError):
            continue
        if not _is_constant(tree) or depth(tree) > max_depth or node_count(tree) > max_nodes:
            continue
        if _value(tree) is None or not any(r.get("status") == "verified" for r in records[tree_hex]):
            continue
        pool[serialize(tree)] = tree
    seed_count = len(pool)
    generated = 0
    # Staged closure: unary exp/log macros and binary EML compositions.
    while pool and generated < budget:
        prior = list(pool.values())
        proposals: dict[bytes, Node] = {}
        for tree in prior:
            proposals[serialize(EML(tree, Leaf(0)))] = EML(tree, Leaf(0))
            proposals[serialize(EML(Leaf(0), EML(EML(Leaf(0), tree), Leaf(0))))] = EML(
                Leaf(0), EML(EML(Leaf(0), tree), Leaf(0)))
        for left in prior:
            for right in prior:
                candidate = EML(left, right)
                proposals[serialize(candidate)] = candidate
        fresh = []
        for key, tree in proposals.items():
            if key in pool or depth(tree) > max_depth or node_count(tree) > max_nodes:
                continue
            if _value(tree) is not None:
                fresh.append((key, tree))
        fresh.sort(key=lambda item: (node_count(item[1]), depth(item[1]), item[0]))
        if not fresh:
            break
        for key, tree in fresh[:budget - generated]:
            pool[key] = tree
            generated += 1

    negatives = []
    for tree in pool.values():
        value = _value(tree)
        if value is not None and value.real < 0 and abs(value.imag) <= real_tolerance * max(1.0, abs(value.real)):
            negatives.append((node_count(tree), depth(tree), serialize(tree), tree, value))
    if not negatives:
        return {"status": "no_negative_real_constant", "method": "bounded_constant_composition"}, {
            "verified_constant_seeds": seed_count, "generated_trees": generated,
            "retained_trees": len(pool), "budget": budget, "depth_limit": max_depth,
            "node_limit": max_nodes}

    # Select by expression complexity, never by proximity to pi.
    negatives.sort(key=lambda item: item[:3])
    _, _, _, negative_tree, negative_value = negatives[0]
    pi_tree = EML(Leaf(0), negative_tree)
    result_value = _value(pi_tree)
    if result_value is None:
        return {"status": "non_finite_log_result", "negative_arg_tree_hex": serialize(negative_tree).hex()}, {
            "verified_constant_seeds": seed_count, "generated_trees": generated,
            "retained_trees": len(pool), "budget": budget, "depth_limit": max_depth,
            "node_limit": max_nodes}

    theta = -result_value.imag
    # These pi comparisons are reporting only; selection above has completed.
    exp_check = cmath.exp(1j * theta)
    record = {
        "schema_version": 1, "kind": "eml_pi_discovery", "status": "numerical_observation",
        "tree_hex": serialize(pi_tree).hex(), "negative_arg_hex": serialize(negative_tree).hex(),
        "expression": pretty(pi_tree), "negative_arg_expression": pretty(negative_tree),
        "numeric_value": {"real": result_value.real, "imag": result_value.imag},
        "negative_argument_value": {"real": negative_value.real, "imag": negative_value.imag},
        "theta": theta,
        "reference_comparisons": {"imag_minus_pi_error": abs(result_value.imag + math.pi),
                                  "theta_minus_pi_error": abs(theta - math.pi),
                                  "exp_i_theta": {"real": exp_check.real, "imag": exp_check.imag},
                                  "exp_i_theta_minus_neg_one_error": abs(exp_check + 1)},
        "method": "bounded_constant_composition", "scope": "imaginary_component",
        "proof": None, "created_at": datetime.now(timezone.utc).isoformat(),
    }
    stats = {"verified_constant_seeds": seed_count, "generated_trees": generated,
             "retained_trees": len(pool), "negative_real_candidates": len(negatives),
             "selected_negative_arg_nodes": node_count(negative_tree),
             "budget": budget, "depth_limit": max_depth, "node_limit": max_nodes}
    return record, stats


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--proof-dir", type=Path, default=Path("proofs"))
    parser.add_argument("--db", type=Path, default=Path("registry.db"))
    parser.add_argument("--out-dir", type=Path, default=Path("pi_discoveries"))
    parser.add_argument("--budget", type=int, default=250)
    parser.add_argument("--max-depth", type=int, default=5)
    parser.add_argument("--max-nodes", type=int, default=17)
    args = parser.parse_args(argv)
    records, stats = discover(DashboardService(args.db, args.proof_dir).proof_records(),
                              budget=args.budget, max_depth=args.max_depth, max_nodes=args.max_nodes)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    if records.get("status") == "numerical_observation":
        output = args.out_dir / (records["tree_hex"] + ".json")
        output.write_text(json.dumps(records, indent=2) + "\n", encoding="utf-8")
        stats["output"] = str(output)
    print(json.dumps({"result": records, "stats": stats}, indent=2))


if __name__ == "__main__":
    main()
