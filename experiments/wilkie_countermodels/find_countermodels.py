#!/usr/bin/env python3
"""Item 8 ($0): Finite counter-models for Wilkie candidates (n6_xy, sizes 2..6).

Uses Z3 bitvector/integer SMT to search for finite magmas (M, *, c1=0) of size
k in 2..6 satisfying:
  1) `unguarded_smaller`: all smaller global (unguarded) rules (size < size(w))
  2) `all_smaller_unconditional`: ALL smaller rules (global + guarded treated
     unconditionally) of size < size(w) — strictly stronger independence proof!

Every discovered model is independently verified by a separate pure-Python
exhaustive evaluator over all k^2 assignments (zero Z3 trust in verification).
"""
from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any

import z3

from eml.canonical import deserialize
from eml.tree import EML, Leaf, Node

ROOT = Path(__file__).resolve().parents[2]
RULES_PATH = ROOT / "laws/rules_n6_xy.json"
SUMMARY_PATH = ROOT / "experiments/exp8_laws_n6_xy_summary.json"
OUT_JSON = ROOT / "docs/research/WILKIE_FINITE_COUNTERMODELS.json"
OUT_MD = ROOT / "docs/research/WILKIE_FINITE_COUNTERMODELS.md"


def parse_rule_trees(rec: dict[str, Any]) -> tuple[Node, Node]:
    return deserialize(bytes.fromhex(rec["lhs_hex"])), deserialize(bytes.fromhex(rec["rhs_hex"]))


def eval_tree_py(node: Node, table: list[list[int]], env: dict[int, int]) -> int:
    if isinstance(node, Leaf):
        return env[node.id]
    a = eval_tree_py(node.left, table, env)
    b = eval_tree_py(node.right, table, env)
    return table[a][b]


def verify_model_independently(
    table: list[list[int]],
    axioms: list[tuple[str, Node, Node]],
    target_lhs: Node,
    target_rhs: Node,
    witness: tuple[int, int],
    *,
    c1: int = 0,
) -> tuple[bool, str]:
    """Independent pure-Python exhaustive verifier (no Z3)."""
    k = len(table)
    if k < 2 or any(len(row) != k for row in table):
        return False, "non-square table"
    for r in range(k):
        for c in range(k):
            v = table[r][c]
            if not isinstance(v, int) or not (0 <= v < k):
                return False, f"out-of-range entry table[{r}][{c}]={v}"
    for name, lhs, rhs in axioms:
        for x in range(k):
            for y in range(k):
                env = {0: c1, 1: x, 2: y}
                if eval_tree_py(lhs, table, env) != eval_tree_py(rhs, table, env):
                    return False, f"axiom {name} failed at (x={x}, y={y})"
    wx, wy = witness
    env = {0: c1, 1: wx, 2: wy}
    lv = eval_tree_py(target_lhs, table, env)
    rv = eval_tree_py(target_rhs, table, env)
    if lv == rv:
        return False, f"target did not fail at witness ({wx}, {wy}): both={lv}"
    return True, f"verified k={k}, {len(axioms)} axioms hold on all {k*k} pairs, target fails at ({wx},{wy}): {lv}!={rv}"


def find_countermodel_z3(
    axioms: list[tuple[str, Node, Node]],
    target_lhs: Node,
    target_rhs: Node,
    max_k: int = 6,
    timeout_ms: int = 3000,
) -> dict[str, Any] | None:
    """Search finite magmas of size k = 2..max_k using Z3 EnumSort + Function."""
    for k in range(2, max_k + 1):
        ctx = z3.Context()
        s = z3.Solver(ctx=ctx)
        s.set("timeout", timeout_ms)
        S, elems = z3.EnumSort(f"M{k}", [f"e{i}" for i in range(k)], ctx=ctx)
        f = z3.Function(f"eml_{k}", S, S, S)

        def encode(node: Node, env: dict[int, Any], memo: dict[Node, Any]):
            if node in memo:
                return memo[node]
            if isinstance(node, Leaf):
                v = env[node.id]
            else:
                v = f(encode(node.left, env, memo), encode(node.right, env, memo))
            memo[node] = v
            return v

        # Ground universal instantiation over all (x, y) in M^2 with c1 = elems[0]
        for _name, lhs, rhs in axioms:
            for x in range(k):
                for y in range(k):
                    env = {0: elems[0], 1: elems[x], 2: elems[y]}
                    memo: dict[Node, Any] = {}
                    s.add(encode(lhs, env, memo) == encode(rhs, env, memo))

        disj = []
        for x in range(k):
            for y in range(k):
                env = {0: elems[0], 1: elems[x], 2: elems[y]}
                memo = {}
                disj.append(encode(target_lhs, env, memo) != encode(target_rhs, env, memo))
        s.add(z3.Or(*disj))

        if s.check() == z3.sat:
            m = s.model()
            elem_to_idx = {str(elems[i]): i for i in range(k)}
            table = [
                [elem_to_idx[str(m.evaluate(f(elems[i], elems[j]), model_completion=True))]
                 for j in range(k)]
                for i in range(k)
            ]
            witness = None
            for x in range(k):
                for y in range(k):
                    env = {0: 0, 1: x, 2: y}
                    if eval_tree_py(target_lhs, table, env) != eval_tree_py(target_rhs, table, env):
                        witness = (x, y)
                        break
                if witness is not None:
                    break
            assert witness is not None
            ok, msg = verify_model_independently(table, axioms, target_lhs, target_rhs, witness, c1=0)
            if not ok:
                raise RuntimeError(f"Independent verification failed: {msg}")
            return {
                "status": "COUNTERMODEL_FOUND",
                "k": k,
                "c1": 0,
                "table": table,
                "witness": list(witness),
                "lhs_val": eval_tree_py(target_lhs, table, {0: 0, 1: witness[0], 2: witness[1]}),
                "rhs_val": eval_tree_py(target_rhs, table, {0: 0, 1: witness[0], 2: witness[1]}),
                "independent_check": msg,
            }
    return None


def main() -> None:
    t0 = time.monotonic()
    rules = json.loads(RULES_PATH.read_text())
    summary = json.loads(SUMMARY_PATH.read_text())
    by_name = {r["name"]: r for r in rules}
    parsed = {r["name"]: parse_rule_trees(r) for r in rules}

    wilkie = summary["wilkie_candidates"]
    results = []

    for w in wilkie:
        name = w["rule"]
        rec = by_name[name]
        sz = rec["size"]
        t_lhs, t_rhs = parsed[name]

        # Set A: smaller unguarded (global) rules only
        ax_unguarded = [
            (r["name"], *parsed[r["name"]])
            for r in rules
            if r["size"] < sz and r["label"] == "global"
        ]
        # Set B: ALL smaller rules (global + guarded treated unconditionally — strictly stronger!)
        ax_all = [
            (r["name"], *parsed[r["name"]])
            for r in rules
            if r["size"] < sz
        ]

        # Try stronger Set B first: if a counter-model works for Set B, it AUTOMATICALLY works for Set A too!
        cm_all = find_countermodel_z3(ax_all, t_lhs, t_rhs, max_k=6, timeout_ms=4000)
        if cm_all is not None:
            ok_a, msg_a = verify_model_independently(
                cm_all["table"], ax_unguarded, t_lhs, t_rhs, tuple(cm_all["witness"]), c1=0
            )
            assert ok_a, msg_a
            cm_ung = {**cm_all, "independent_check": msg_a}
        else:
            cm_ung = find_countermodel_z3(ax_unguarded, t_lhs, t_rhs, max_k=6, timeout_ms=4000)

        row = {
            "rule": name,
            "size": sz,
            "label": rec["label"],
            "lhs": rec["lhs"],
            "rhs": rec["rhs"],
            "n_smaller_unguarded": len(ax_unguarded),
            "n_smaller_all": len(ax_all),
            "vs_unguarded_smaller": cm_ung if cm_ung else {"status": "NO_MODEL_UP_TO_K6"},
            "vs_all_smaller_unconditional": cm_all if cm_all else {"status": "NO_MODEL_UP_TO_K6"},
        }
        results.append(row)
        print(
            f"{name:7s} sz={sz} {rec['label']:9s} | "
            f"unguarded={row['vs_unguarded_smaller']['status']}(k={row['vs_unguarded_smaller'].get('k')}) | "
            f"all_uncond={row['vs_all_smaller_unconditional']['status']}(k={row['vs_all_smaller_unconditional'].get('k')})",
            flush=True,
        )

    n_ung = sum(r["vs_unguarded_smaller"]["status"] == "COUNTERMODEL_FOUND" for r in results)
    n_all = sum(r["vs_all_smaller_unconditional"]["status"] == "COUNTERMODEL_FOUND" for r in results)
    elapsed = round(time.monotonic() - t0, 2)
    out = {
        "date": "2026-12-25",
        "source_rules": str(RULES_PATH.relative_to(ROOT)),
        "source_summary": str(SUMMARY_PATH.relative_to(ROOT)),
        "max_k": 6,
        "total_wilkie_candidates": len(results),
        "proved_not_derivable_from_smaller_unguarded": n_ung,
        "proved_not_derivable_from_all_smaller_unconditional": n_all,
        "undecided_up_to_k6_unguarded": len(results) - n_ung,
        "elapsed_s": elapsed,
        "note": "A verified finite counter-model proves non-derivability from the stated axiom set under equational logic. Finding none up to k=6 proves nothing.",
        "results": results,
    }
    OUT_JSON.write_text(json.dumps(out, indent=2) + "\n")
    print(f"\nDONE in {elapsed}s: {n_ung}/{len(results)} vs smaller unguarded, {n_all}/{len(results)} vs ALL smaller unconditional")


if __name__ == "__main__":
    main()
