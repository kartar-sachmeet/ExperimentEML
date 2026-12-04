"""Bounded numerical discovery of possible EML identities.

Numerical matches are evidence for a conjecture only.  A record is marked
verified solely when the Lean verifier returns its verified status.
"""
from __future__ import annotations

import argparse
from dataclasses import asdict
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import random
from typing import Callable, Iterable

from eml.canonical import deserialize, serialize
from eml.dashboard import DashboardService
from eml.lean_verify import DOMAINS, verify
from eml.numeric import eval_tree
from eml.novelty import classify_relationship
from eml.tree import EML, Leaf, Node, depth, node_count, pretty

DEFAULT_DOMAIN = "x_positive"
MAX_DEPTH = 12
MAX_NODES = 31
MAX_GENERATED = 100
REL_TOL = 1e-9


def _exp(tree: Node) -> Node:
    return EML(tree, Leaf(0))


def _log(tree: Node) -> Node:
    return EML(Leaf(0), EML(EML(Leaf(0), tree), Leaf(0)))


def _expression(tree: Node) -> str:
    """Render recognized exp/log macros compactly, preserving raw EML otherwise."""
    if isinstance(tree, Leaf):
        return {0: "1", 1: "x", 2: "y", 3: "z"}.get(tree.id, pretty(tree))
    if isinstance(tree, EML) and tree.right == Leaf(0):
        return f"exp({_expression(tree.left)})"
    if (isinstance(tree, EML) and tree.left == Leaf(0) and isinstance(tree.right, EML)
            and isinstance(tree.right.left, EML) and tree.right.left.left == Leaf(0)
            and tree.right.right == Leaf(0)):
        return f"log({_expression(tree.right.left.right)})"
    return f"eml({_expression(tree.left)}, {_expression(tree.right)})"


def _samples(domain: str, count: int, seed: int):
    rng = random.Random(seed)
    for i in range(count):
        def broad_complex():
            value = complex(rng.uniform(-2.0, 2.0), rng.uniform(-5.0, 5.0))
            if abs(value.imag) < 0.04 and value.real <= 0:
                value += 0.15j
            return value
        def off_cut_complex():
            # OffCut excludes zero and the negative real axis under the
            # project's principal-log predicate.
            value = broad_complex()
            if abs(value.imag) < 0.04 and value.real < 0:
                value += 0.2j
            if abs(value) < 0.04:
                value += 0.2
            return value
        if domain == "all_complex":
            x = complex(rng.uniform(-1.1, 1.2), rng.uniform(-4.0, 4.0))
            # Keep off the principal log cut for robust numerical comparisons.
            if abs(x.imag) < 0.04 and x.real <= 0:
                x += 0.15j
            y = complex(rng.uniform(-1.1, 1.2), rng.uniform(-4.0, 4.0))
            z = complex(rng.uniform(-1.1, 1.2), rng.uniform(-4.0, 4.0))
        elif domain == "x_real":
            x = complex(rng.uniform(-2.0, 2.0), 0)
        elif domain == "x_gt_one":
            x = complex(math.e if i == 0 else 1.1 + rng.random() * 2.5, 0)
        elif domain == "x_gt_e":
            x = complex(math.e + 0.1 + rng.random() * 2.5, 0)
        else:  # Positive real domains, with a wide log scale.
            low = math.exp(-1.8)
            x = complex(1.0 if domain == "x_positive" and i == 0 else math.exp(rng.uniform(math.log(low), 1.7)), 0)
        y, z = broad_complex(), broad_complex()
        if domain in {"x_real", "x_positive", "x_gt_one", "x_gt_e"}:
            if i == 0:
                y, z = 0j, 0j
            elif i == 1:
                y, z = complex(-1, 0), complex(-2, 0)
        if domain == "principal_strip":
            x, y, z = (complex(rng.uniform(0.15, 2.5), rng.uniform(-1.3, 1.3)) for _ in range(3))
        elif domain == "off_cut":
            x, y, z = off_cut_complex(), off_cut_complex(), off_cut_complex()
        yield {"x": x, "y": y, "z": z}


def _finite_value(tree: Node, env: dict) -> complex | None:
    try:
        value = eval_tree(tree, env)
        if not math.isfinite(value.real) or not math.isfinite(value.imag):
            return None
        return value
    except (ValueError, OverflowError, ZeroDivisionError):
        return None


def _compare(lhs: Node, rhs: Node, samples: list[dict]) -> tuple[int, int, float, dict | None]:
    valid = 0
    skipped = 0
    max_error = 0.0
    for env in samples:
        a, b = _finite_value(lhs, env), _finite_value(rhs, env)
        if a is None or b is None:
            skipped += 1
            continue
        error = abs(a - b) / max(1.0, abs(a), abs(b))
        if not math.isfinite(error):
            skipped += 1
            continue
        max_error = max(max_error, error)
        valid += 1
        if error > REL_TOL:
            enc = lambda v: {"real": v.real, "imag": v.imag}
            return valid, skipped, error, {"inputs": {k: enc(v) for k, v in env.items()}, "lhs": enc(a), "rhs": enc(b), "relative_error": error}
    return valid, skipped, max_error, None


def _valid_seed_records(records: dict[str, list[dict]]) -> list[tuple[Node, list[str]]]:
    seeds = []
    for tree_hex in sorted(records):
        try:
            tree = deserialize(bytes.fromhex(tree_hex))
        except (ValueError, RecursionError):
            continue
        def evaluable(node):
            if isinstance(node, Leaf): return node.id <= 3
            return evaluable(node.left) and evaluable(node.right)
        if not evaluable(tree):
            continue
        valid = [r for r in records[tree_hex] if r.get("status") == "verified"]
        if valid:
            sources = sorted({str(r.get("source_sha256", "")) for r in valid if r.get("source_sha256")})
            seeds.append((tree, sources))
    return seeds


def merge_verified_conjecture_seeds(proof_records: dict[str, list[dict]],
                                    conjecture_records: Iterable[dict]) -> tuple[dict[str, list[dict]], int]:
    """Add both trees from Lean-verified conjectures as reusable macro seeds."""
    merged = {key: list(values) for key, values in proof_records.items()}
    seen = {(key, str(r.get("source_sha256", ""))) for key, values in merged.items() for r in values}
    added_trees = set()
    for record in conjecture_records:
        if not isinstance(record, dict) or record.get("status") != "verified":
            continue
        domain = record.get("domain")
        proof = record.get("proof")
        if domain not in DOMAINS or not isinstance(proof, dict) or proof.get("status") != "verified":
            continue
        source_hash = proof.get("source_sha256")
        if not isinstance(source_hash, str) or len(source_hash) != 64:
            continue
        for key in (record.get("lhs_tree_hex"), record.get("rhs_tree_hex")):
            if not isinstance(key, str):
                continue
            try:
                tree = deserialize(bytes.fromhex(key))
            except (ValueError, RecursionError):
                continue
            if serialize(tree).hex() != key:
                continue
            if (key, source_hash) in seen:
                continue
            merged.setdefault(key, []).append({"status": "verified", "domain": domain,
                                                "source_sha256": source_hash, "tree_hex": key})
            seen.add((key, source_hash))
            added_trees.add(key)
    return merged, len(added_trees)


def _generate(seeds: list[tuple[Node, list[str]]], budget: int):
    """Fair bounded mix of unary macros and raw ordered EML compositions."""
    found: dict[bytes, tuple[Node, set[str]]] = {}
    queue: list[Node] = []
    for tree, sources in seeds:
        if len(found) >= budget:
            break
        key = serialize(tree)
        if key not in found and depth(tree) <= MAX_DEPTH and node_count(tree) <= MAX_NODES:
            found[key] = (tree, set(sources)); queue.append(tree)
    index = 0
    while index < len(queue) and len(found) < budget:
        tree = queue[index]; index += 1
        basis = [item[0] for item in seeds[:8]]
        tree_sources = set(found[serialize(tree)][1])
        # Rotate through small verified bases so the queue includes genuine
        # two-sided constructions as well as exp/log macro chains.
        proposals = [(_exp(tree), tree_sources), (_log(tree), tree_sources)]
        for offset in (0, 3):
            if basis:
                operand = basis[(index - 1 + offset) % len(basis)]
                operand_sources = set(found[serialize(operand)][1])
                combined_sources = tree_sources | operand_sources
                proposals.extend(((EML(tree, operand), combined_sources),
                                  (EML(operand, tree), combined_sources)))
        for nxt, sources in proposals:
            if depth(nxt) > MAX_DEPTH or node_count(nxt) > MAX_NODES:
                continue
            key = serialize(nxt)
            if key not in found and len(found) < budget:
                found[key] = (nxt, set(sources)); queue.append(nxt)
    return found


def generate_conjectures(records: dict[str, list[dict]], *, domain: str = DEFAULT_DOMAIN,
                         max_candidates: int = 12, max_proofs: int = 6,
                         no_prove: bool = False, include_known_rewrites: bool = False,
                         lake: str = "lake",
                         verifier: Callable = verify, budget: int = MAX_GENERATED,
                         discovery_n: int = 24, holdout_n: int = 32) -> tuple[list[dict], dict]:
    if domain not in DOMAINS:
        raise ValueError(f"Unsupported domain: {domain}")
    if max_candidates < 0 or max_proofs < 0 or budget < 0:
        raise ValueError("limits must be nonnegative")
    if discovery_n < 8 or holdout_n < 8:
        raise ValueError("discovery_n and holdout_n must each be at least 8")
    seeds = _valid_seed_records(records)
    trees = _generate(seeds, budget)
    ordered = sorted(trees.values(), key=lambda item: (depth(item[0]), node_count(item[0]), serialize(item[0])))
    discovery = list(_samples(domain, discovery_n, 0xE771))
    holdout = list(_samples(domain, holdout_n, 0xA115))
    candidates = []
    considered = 0
    for i, (lhs, lhs_sources) in enumerate(ordered):
        for rhs, rhs_sources in ordered[i + 1:]:
            if serialize(lhs) == serialize(rhs):
                continue
            candidate_lhs, candidate_rhs = lhs, rhs
            candidate_lhs_sources, candidate_rhs_sources = lhs_sources, rhs_sources
            considered += 1
            # Orient each identity from the larger construction to its simpler form.
            if (node_count(candidate_lhs), serialize(candidate_lhs)) < (node_count(candidate_rhs), serialize(candidate_rhs)):
                candidate_lhs, candidate_rhs = candidate_rhs, candidate_lhs
                candidate_lhs_sources, candidate_rhs_sources = candidate_rhs_sources, candidate_lhs_sources
            classification = classify_relationship(candidate_lhs, candidate_rhs, domain)
            if classification["novelty"] == "known_rewrite" and not include_known_rewrites:
                continue
            dv, ds, de, dw = _compare(candidate_lhs, candidate_rhs, discovery)
            # No invalid samples and all points are required for a match.
            if dv != discovery_n or ds or de > REL_TOL:
                continue
            hv, hs, he, hw = _compare(candidate_lhs, candidate_rhs, holdout)
            evidence = {"discovery_samples": dv, "discovery_skipped": ds,
                        "discovery_max_relative_error": de, "holdout_samples": hv,
                        "holdout_skipped": hs, "holdout_max_relative_error": he,
                        "max_relative_error": max(de, he),
                        "relative_tolerance": REL_TOL}
            status = "numerical_candidate"
            proof = None
            if hv != holdout_n or hs or he > REL_TOL:
                status = "error" if hw is None else "counterexample"
            if hw is not None:
                evidence["witness"] = hw
            elif status == "error":
                evidence["failure_reason"] = "heldout evaluation was incomplete or non-finite"
            ident = hashlib.sha256(serialize(candidate_lhs).hex().encode() + b"\0" + serialize(candidate_rhs).hex().encode() + b"\0" + domain.encode()).hexdigest()
            candidates.append({"schema_version": 1, "kind": "eml_conjecture", "id": ident,
                "lhs_tree_hex": serialize(candidate_lhs).hex(), "rhs_tree_hex": serialize(candidate_rhs).hex(),
                "lhs_expression": _expression(candidate_lhs), "rhs_expression": _expression(candidate_rhs),
                "lhs_pretty": pretty(candidate_lhs), "rhs_pretty": pretty(candidate_rhs), "domain": domain,
                **classification,
                "status": status, "evidence": evidence, "proof": proof,
                "provenance": {"seed_source_sha256": sorted(set(candidate_lhs_sources) | set(candidate_rhs_sources)),
                               "seed_library_domains": sorted({str(r.get("domain")) for rs in records.values() for r in rs if r.get("status") == "verified"}),
                               "method": "bounded_composition"},
                "created_at": datetime.now(timezone.utc).isoformat()})
    # Keep only a few representatives of each sampled value class. Prefer a
    # composed lhs and a compact rhs so the workbench surfaces useful forms.
    def has_x(tree):
        return (isinstance(tree, Leaf) and tree.id == 1) or (isinstance(tree, EML) and (has_x(tree.left) or has_x(tree.right)))
    def priority(c):
        left = deserialize(bytes.fromhex(c["lhs_tree_hex"]))
        right = deserialize(bytes.fromhex(c["rhs_tree_hex"]))
        generated = depth(left) > max((depth(t) for t, _ in seeds), default=0) or depth(right) > max((depth(t) for t, _ in seeds), default=0)
        useful = int(has_x(left) or has_x(right))
        return (-int(generated), -useful, node_count(right), -max(depth(left), depth(right)), c["id"])
    # Numerical signatures form a practical equivalence class for queue
    # diversity; they never contribute to proof status.
    classes: dict[tuple, int] = {}
    diverse = []
    for c in sorted(candidates, key=priority):
        tree = deserialize(bytes.fromhex(c["lhs_tree_hex"]))
        signature = tuple((round(v.real, 7), round(v.imag, 7)) if (v := _finite_value(tree, e)) is not None else None for e in discovery[:8])
        if classes.get(signature, 0) >= 3:
            continue
        classes[signature] = classes.get(signature, 0) + 1
        diverse.append(c)
        if len(diverse) >= max_candidates:
            break
    candidates = diverse if max_candidates else []
    proofs_used = 0
    if not no_prove:
        for item in candidates:
            if item["status"] != "numerical_candidate":
                continue
            if proofs_used >= max_proofs:
                continue
            proofs_used += 1
            result = verifier(deserialize(bytes.fromhex(item["lhs_tree_hex"])),
                              deserialize(bytes.fromhex(item["rhs_tree_hex"])), domain, lake=lake)
            item["proof"] = asdict(result)
            item["status"] = "verified" if result.status == "verified" else result.status
    stats = {"seed_trees": len(seeds), "generated_trees": len(trees),
             "considered_pairs": considered, "numerical_matches": len(candidates),
             "proofs_attempted": proofs_used, "depth_limit": MAX_DEPTH, "node_limit": MAX_NODES}
    return candidates, stats


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=Path("registry.db"))
    parser.add_argument("--proof-dir", type=Path, default=Path("proofs"))
    parser.add_argument("--conjecture-dir", type=Path, default=Path("conjectures"))
    parser.add_argument("--out-dir", type=Path, default=Path("conjectures"))
    parser.add_argument("--domain", choices=DOMAINS, default=DEFAULT_DOMAIN)
    parser.add_argument("--lake", default=os.environ.get("EML_LAKE", "lake"))
    parser.add_argument("--max-candidates", type=int, default=12)
    parser.add_argument("--max-proofs", type=int, default=6)
    parser.add_argument("--no-prove", action="store_true")
    parser.add_argument("--include-known-rewrites", action="store_true",
                        help="Keep domain-normalized exp/log rewrites for diagnostics")
    args = parser.parse_args(argv)
    service = DashboardService(args.db, args.proof_dir, conjecture_dir=args.conjecture_dir)
    proof_records = service.proof_records()
    conjecture_records = service.conjecture_records()
    seed_records, feedback_seed_trees = merge_verified_conjecture_seeds(proof_records, conjecture_records)
    candidates, stats = generate_conjectures(seed_records, domain=args.domain,
        max_candidates=args.max_candidates, max_proofs=args.max_proofs,
        no_prove=args.no_prove, include_known_rewrites=args.include_known_rewrites, lake=args.lake)
    stats["proof_seed_trees"] = len(proof_records)
    stats["verified_conjecture_feedback_trees"] = feedback_seed_trees
    args.out_dir.mkdir(parents=True, exist_ok=True)
    for record in candidates:
        (args.out_dir / f"{record['id']}.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({**stats, "written": len(candidates), "out_dir": str(args.out_dir)}, indent=2))


if __name__ == "__main__":
    main()
