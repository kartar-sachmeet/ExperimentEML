"""Experiment 5 driver: inverse search for keystone targets, with Goal-B
leverage metric, discovery log, and swamp-free minting."""
from __future__ import annotations

import argparse
import cmath
import json
from pathlib import Path

from eml.cluster import EquivalenceClass
from eml.inverse_search import (
    Solver, build_atoms, build_oracle, raw_sig_of_callable,
    raw_sig_of_tree, round_key, verify_construction,
)
from eml.reference import REFERENCE_SIGNATURES
from eml.registry import Registry
from eml.signature import Signature
from eml.tree import EML, Leaf, Node, depth as tree_depth, pretty

DB = Path(__file__).parent.parent / "registry.db"
TARGETS = [
    ("x_plus_1",  lambda e: e["x"] + 1),
    ("neg_x",     lambda e: -e["x"]),
    ("inv_x",     lambda e: 1 / e["x"]),
    ("x_squared", lambda e: e["x"] ** 2),
    ("sqrt_x",    lambda e: e["x"] ** 0.5),
    ("exp_neg_x", lambda e: cmath.exp(-e["x"])),
]


def _bf_to_depth(d: int) -> float:
    """Extrapolated brute-force class count to reach tree depth d
    (Exp 4 curve: depth 6 = 261,880 classes, ~3.5x per level)."""
    return 261880.0 if d <= 6 else 261880.0 * (3.5 ** (d - 6))


def _all_subtrees(tree: Node):
    yield tree
    if isinstance(tree, EML):
        yield from _all_subtrees(tree.left)
        yield from _all_subtrees(tree.right)


def _sig_of(tree: Node) -> Signature:
    return round_key(raw_sig_of_tree(tree))


def run_target(reg: Registry, solver: Solver, name: str, fn, max_depth: int,
               lean_domain: str | None = None, lean_lake: str = "lake") -> dict:
    target = raw_sig_of_callable(fn)
    found, depth, rt, mb = solver.iterative_deepening(target, max_depth)
    out = {"name": name, "found": found is not None, "depth": depth,
           "runtime_s": rt, "peak_mb": mb, "stats": dict(solver.stats),
           "newly_minted": 0, "tree": None, "verified": None}
    if found is None:
        return out
    ok, err = verify_construction(found.tree, target)
    out["verified"] = ok
    out["tree"] = pretty(found.tree)
    if not ok:
        return out  # sound: never mint an unverified tree
    if lean_domain is not None:
        from dataclasses import asdict
        from eml.lean_verify import verify
        proof = verify(found.tree, name, lean_domain, lake=lean_lake)
        out["formal_proof"] = asdict(proof)
        # Opt-in formal mode requires a kernel-checked proof before minting.
        if not proof.verified:
            return out
    guided = solver.stats["solve_calls"] + solver.stats["inversions"]
    out["goal_b"] = {"guided": guided, "bf_to_depth": _bf_to_depth(depth),
                     "leverage": _bf_to_depth(depth) / max(1, guided)}
    # Swamp-free mint: the target itself + any on-path subtree that is BOTH new
    # and a reference match. Arbitrary intermediates are never minted.
    minted = 0
    for sub in _all_subtrees(found.tree):
        sig = _sig_of(sub)
        ref = next((n for n, rs in REFERENCE_SIGNATURES.items() if rs == sig), None)
        if ref is None:
            continue
        if lean_domain is not None:
            # A proof about the root does not certify a numerical name assigned
            # to a subtree. Check each named subtree before storing it too.
            subproof = (proof if sub == found.tree and ref == name else
                        verify(sub, ref, lean_domain, lake=lean_lake))
            out.setdefault("subtree_proofs", []).append(asdict(subproof))
            if not subproof.verified:
                continue
        existing = reg.lookup_by_tree(sub)
        if existing is None:
            cls = EquivalenceClass(signature=sig, members=[sub])
            reg.mint(cls, name=ref, source_experiment="exp5_inverse")
            minted += 1
        elif existing.name is None:
            reg.set_name(existing.token_id, ref)
    out["newly_minted"] = minted
    return out


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--db", default=str(DB))
    p.add_argument("--max-depth", type=int, default=10)
    p.add_argument("--summary", default=str(Path(__file__).parent / "exp5_summary.json"))
    p.add_argument("--discovery-log", default=str(Path(__file__).parent / "exp5_discovery_log.json"))
    from eml.lean_verify import DOMAINS
    p.add_argument("--lean-domain", choices=DOMAINS,
                   help="Require a Lean proof before minting; verified still denotes the numerical check")
    p.add_argument("--lean-lake", default="lake")
    args = p.parse_args()

    with Registry(Path(args.db)) as reg:
        atoms, oracle = build_atoms(reg), build_oracle(reg)
        results, discoveries = [], []
        for name, fn in TARGETS:
            solver = Solver(atoms, oracle)   # fresh stats per target
            r = run_target(reg, solver, name, fn, args.max_depth,
                           args.lean_domain, args.lean_lake)
            results.append(r)
            status = (f"depth {r['depth']} (verified={r['verified']})"
                      if r["found"] else "NOT FOUND (branch-cut caveat applies)")
            print(f"{name:12} {status}")
            formally_accepted = (args.lean_domain is None or
                                 r.get("formal_proof", {}).get("status") == "verified")
            if args.lean_domain is not None and "formal_proof" in r:
                print(f"             Lean: {r['formal_proof']['status']} ({args.lean_domain})")
            if r["found"] and r["verified"] and formally_accepted:
                print(f"             {r['tree']}")
                print(f"             Goal-B leverage ~ {r['goal_b']['leverage']:.2e}x "
                      f"(guided {r['goal_b']['guided']} vs bf {r['goal_b']['bf_to_depth']:.2e})")
                discovery = {"name": name, "depth": r["depth"], "tree": r["tree"]}
                if "formal_proof" in r:
                    discovery["formal_proof"] = r["formal_proof"]
                discoveries.append(discovery)
        Path(args.summary).write_text(json.dumps(results, indent=2, default=str))
        Path(args.discovery_log).write_text(json.dumps(discoveries, indent=2))
        print("registry total now:", reg.stats()["total"])


if __name__ == "__main__":
    main()
