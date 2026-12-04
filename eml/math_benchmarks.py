"""Deterministic numerical milestones for EML arithmetic and trigonometry.

Results are finite-sample evidence only. This module never upgrades a numeric
match to a Lean proof; every result carries an explicit proof status.
"""
from __future__ import annotations

import argparse
from collections import Counter
import json
import math
from typing import Callable, Mapping

from eml.canonical import serialize
from eml.constants import integer_tree, minus_one
from eml.numeric import eval_tree
from eml.tree import EML, Leaf, Node, depth, node_count, pretty, var

STATUS_NUMERIC_PASS = "numeric_pass"
STATUS_NUMERIC_COUNTEREXAMPLE = "numeric_counterexample"
STATUS_INCONCLUSIVE = "inconclusive"
STATUS_AWAITING_CONSTRUCTION = "awaiting_construction"

DEFAULT_REL_TOL = 1e-9
DEFAULT_MAX_NODES = 20_000
DEFAULT_MAX_DEPTH = 96
_PAIR_SAMPLES = ((0.0, 0.0), (0.0, 1.0), (1.0, 0.0), (-1.0, 1.0),
                 (0.25, -0.5), (2.0, -2.0))
_POSITIVE_PAIRS = ((0.125, 1.0), (1.0, 1.0), (2.0, 4.0), (8.0, 0.5))
_TRIG_SAMPLES = (0.0, 0.125, 0.25, 0.5, 0.75, 1.0)


def _complex_json(value: complex) -> dict[str, float]:
    return {"real": float(value.real), "imag": float(value.imag)}


def _finite(value: complex) -> bool:
    return math.isfinite(value.real) and math.isfinite(value.imag)


def _relative_error(actual: complex, expected: complex) -> float:
    return abs(actual - expected) / max(1.0, abs(actual), abs(expected))


def _candidate_record(tree: Node) -> dict:
    raw = serialize(tree)
    return {"pretty": pretty(tree), "tree_hex": raw.hex(),
            "depth": depth(tree), "node_count": node_count(tree)}


def _result(case_id: str, title: str, category: str, domain: str,
            candidates: list[Node] | None, samples: list[tuple[dict, Callable[[dict], complex]]],
            *, evaluator: Callable = eval_tree, tolerance: float = DEFAULT_REL_TOL,
            max_nodes: int = DEFAULT_MAX_NODES, max_depth: int = DEFAULT_MAX_DEPTH,
            check: Callable[[list[Node], dict], complex] | None = None,
            awaiting_reason: str = "Candidate construction is not available.") -> dict:
    """Evaluate a single benchmark without treating evidence as certification."""
    base = {"id": case_id, "title": title, "category": category, "domain": domain,
            "status": STATUS_AWAITING_CONSTRUCTION, "proof_status": "not_attempted",
            "proof": None, "evidence": {"relative_tolerance": tolerance,
                "samples_requested": len(samples), "samples_evaluated": 0,
                "samples_skipped": 0, "max_relative_error": None},
            "candidates": [_candidate_record(t) for t in candidates] if candidates else [],
            "witness": None, "reason": None}
    if not candidates:
        base["reason"] = awaiting_reason
        return base
    tree_nodes = sum(node_count(t) for t in candidates)
    tree_depth = max(depth(t) for t in candidates)
    base["evidence"].update({"candidate_node_count": tree_nodes, "candidate_max_depth": tree_depth})
    if tree_nodes > max_nodes:
        base["status"] = STATUS_INCONCLUSIVE
        base["reason"] = f"Candidate set exceeds the node budget ({tree_nodes} > {max_nodes})."
        return base
    if tree_depth > max_depth:
        base["status"] = STATUS_INCONCLUSIVE
        base["reason"] = f"Candidate tree exceeds the depth budget ({tree_depth} > {max_depth})."
        return base

    valid = skipped = 0
    worst = 0.0
    for env, expected_fn in samples:
        try:
            actuals = [complex(evaluator(tree, env)) for tree in candidates]
            actual = complex(check(candidates, env)) if check is not None else actuals[0]
            expected = complex(expected_fn(env))
            if not _finite(expected) or any(not _finite(value) for value in actuals) or not _finite(actual):
                skipped += 1
                continue
            error = _relative_error(actual, expected)
            valid += 1
            worst = max(worst, error)
            if error > tolerance:
                base["status"] = STATUS_NUMERIC_COUNTEREXAMPLE
                base["witness"] = {"inputs": {k: _complex_json(complex(v)) for k, v in env.items()},
                    "actual": _complex_json(actual), "expected": _complex_json(expected),
                    "relative_error": error}
                break
        except (ArithmeticError, OverflowError, RecursionError, ValueError, ZeroDivisionError, KeyError) as exc:
            skipped += 1
            if base["reason"] is None:
                base["reason"] = f"Sample evaluation was inconclusive: {type(exc).__name__}: {exc}"
    base["evidence"].update({"samples_evaluated": valid, "samples_skipped": skipped,
                            "max_relative_error": worst if valid else None})
    if base["status"] != STATUS_NUMERIC_COUNTEREXAMPLE:
        if valid == len(samples) and valid > 0:
            base["status"] = STATUS_NUMERIC_PASS
            base["reason"] = "All deterministic samples matched within tolerance; no Lean proof was attempted."
        else:
            base["status"] = STATUS_INCONCLUSIVE
            if base["reason"] is None:
                base["reason"] = "No finite evaluation was available for every requested sample."
    return base


def _single_tree(tree: Node | None, samples: list[tuple[dict, Callable[[dict], complex]]], **kwargs) -> dict:
    return _result(candidates=[tree] if tree is not None else None, samples=samples, **kwargs)


def _binary_samples(pairs, op: Callable[[float, float], float]):
    return [({"x": complex(x), "y": complex(y)}, lambda _env, x=x, y=y: complex(op(x, y)))
            for x, y in pairs]


def _load_trig_candidates() -> tuple[Node | None, Node | None]:
    try:
        from eml.trigonometry import sin_tree, cos_tree
        return sin_tree(), cos_tree()
    except (ImportError, AttributeError, RuntimeError, ValueError):
        return None, None


def _arithmetic_cases() -> list[dict]:
    from eml.real_arithmetic import (add_real_tree, subtract_real_tree,
        multiply_real_tree, divide_positive_tree)

    cases = []
    for number in (0, 1, 2, 7, 37):
        tree = integer_tree(number)
        cases.append({"id": f"arithmetic.integer.{number}", "title": f"integer construction equals {number}",
            "category": "arithmetic", "domain": "constant", "candidate": tree,
            "samples": [({}, lambda _env, n=number: complex(n))]})
    cases.append({"id": "arithmetic.integer.minus_one", "title": "minus-one construction equals -1",
        "category": "arithmetic", "domain": "constant", "candidate": minus_one(),
        "samples": [({}, lambda _env: -1 + 0j)]})

    x, y = var("x"), var("y")
    operations = (
        ("add", "zero and signed boundaries", add_real_tree(x, y), _PAIR_SAMPLES, lambda a, b: a + b),
        ("subtract", "zero and signed boundaries", subtract_real_tree(x, y), _PAIR_SAMPLES, lambda a, b: a - b),
        ("multiply", "zero and signed boundaries", multiply_real_tree(x, y), _PAIR_SAMPLES, lambda a, b: a * b),
        ("divide_positive", "positive boundary values", divide_positive_tree(x, y), _POSITIVE_PAIRS, lambda a, b: a / b),
    )
    for operation, label, tree, pairs, fn in operations:
        cases.append({"id": f"arithmetic.real.{operation}", "title": f"real {operation}: {label}",
            "category": "arithmetic", "domain": "real x,y; positive x,y for divide_positive",
            "candidate": tree, "samples": _binary_samples(pairs, fn)})
    return cases


def _trig_cases(sin_node: Node | None, cos_node: Node | None) -> list[dict]:
    samples_x = _TRIG_SAMPLES
    x_samples = [({"x": complex(x)}, lambda _env, x=x: complex(math.sin(x))) for x in samples_x]
    cos_samples = [({"x": complex(x)}, lambda _env, x=x: complex(math.cos(x))) for x in samples_x]
    odd_samples = [({"x": complex(x)}, lambda _env: complex(0)) for x in samples_x]
    even_samples = [({"x": complex(x)}, lambda _env: complex(0)) for x in samples_x]

    # Parity cases use custom evaluators over the paired +/-x inputs. Their
    # residuals are checked in `_result_pair`, preserving per-point evidence.
    return [
        {"id": "trigonometry.sin_values", "title": "constructed sine matches sin(x)",
         "category": "trigonometry", "domain": "x in [0,1]", "candidate": sin_node, "samples": x_samples},
        {"id": "trigonometry.cos_values", "title": "constructed cosine matches cos(x)",
         "category": "trigonometry", "domain": "x in [0,1]", "candidate": cos_node, "samples": cos_samples},
        {"id": "trigonometry.sin_odd", "title": "sine odd symmetry: sin(-x) + sin(x) = 0",
         "category": "trigonometry", "domain": "numeric x in [0,1], paired evaluations at ±x",
         "candidate": sin_node, "samples": odd_samples, "pair": "odd"},
        {"id": "trigonometry.cos_even", "title": "cosine even symmetry: cos(-x) - cos(x) = 0",
         "category": "trigonometry", "domain": "numeric x in [0,1], paired evaluations at ±x",
         "candidate": cos_node, "samples": even_samples, "pair": "even"},
        {"id": "trigonometry.pythagorean", "title": "Pythagorean identity: sin(x)^2 + cos(x)^2 = 1",
         "category": "trigonometry", "domain": "x in [0,1]",
         "candidate_pair": [sin_node, cos_node] if sin_node is not None and cos_node is not None else None,
         "samples": [({"x": complex(x)}, lambda _env: 1 + 0j) for x in samples_x], "pair": "pythagorean"},
    ]


def _run_pair_case(case: dict, *, evaluator: Callable, tolerance: float,
                   max_nodes: int, max_depth: int) -> dict:
    trees = case.get("candidate_pair")
    if trees is None and case.get("candidate") is not None:
        trees = [case["candidate"]]
    check = None
    if case.get("pair") in {"odd", "even"}:
        # One tree is evaluated at the sampled positive and negative inputs.
        tree = case.get("candidate")
        if tree is None:
            trees = None
        else:
            def paired_eval(nodes, env):
                node = nodes[0]
                xval = complex(env["x"])
                left = complex(evaluator(node, {"x": -xval}))
                right = complex(evaluator(node, {"x": xval}))
                return left + right if case["pair"] == "odd" else left - right
            trees = [tree]
            check = paired_eval
    elif case.get("pair") == "pythagorean":
        if trees:
            def paired_eval(_nodes, env):
                s = complex(evaluator(trees[0], env)); c = complex(evaluator(trees[1], env))
                return s * s + c * c
            check = paired_eval
    return _result(case["id"], case["title"], case["category"], case["domain"], trees,
                   case["samples"], evaluator=evaluator, check=check,
                   tolerance=tolerance, max_nodes=max_nodes, max_depth=max_depth,
                   awaiting_reason="Required EML candidate construction is not available yet.")


def run_benchmarks(*, include_trigonometry: bool = True,
                   candidate_overrides: Mapping[str, Node | None] | None = None,
                   evaluator: Callable = eval_tree, tolerance: float = DEFAULT_REL_TOL,
                   max_nodes: int = DEFAULT_MAX_NODES, max_depth: int = DEFAULT_MAX_DEPTH) -> dict:
    """Run the fixed suite and return JSON-serializable dashboard-ready results.

    `candidate_overrides` is useful for testing candidate failures and can also
    let callers benchmark a revised tree without changing the standard suite.
    A `None` override records an awaiting-construction result.
    """
    if tolerance <= 0 or not math.isfinite(tolerance):
        raise ValueError("tolerance must be finite and positive")
    if max_nodes < 1:
        raise ValueError("max_nodes must be positive")
    if max_depth < 0:
        raise ValueError("max_depth must be nonnegative")
    overrides = dict(candidate_overrides or {})
    cases = _arithmetic_cases()
    if include_trigonometry:
        sin_node, cos_node = _load_trig_candidates()
        cases.extend(_trig_cases(sin_node, cos_node))
    items = []
    for case in cases:
        case_id = case["id"]
        if case_id in overrides:
            override = overrides[case_id]
            if "candidate_pair" in case:
                case["candidate_pair"] = [override, case["candidate_pair"][1]] if override is not None and case["candidate_pair"] else None
            else:
                case["candidate"] = override
        items.append(_run_pair_case(case, evaluator=evaluator, tolerance=tolerance,
                                    max_nodes=max_nodes, max_depth=max_depth))
    statuses = Counter(item["status"] for item in items)
    return {"suite": "eml_math_benchmarks_v1", "deterministic": True,
            "numerical_tolerance": tolerance, "proofs_attempted": False,
            "summary": {"total": len(items), "by_status": dict(statuses)}, "items": items}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--no-trigonometry", action="store_true", help="Run arithmetic milestones only")
    parser.add_argument("--max-nodes", type=int, default=DEFAULT_MAX_NODES)
    parser.add_argument("--tolerance", type=float, default=DEFAULT_REL_TOL)
    parser.add_argument("--pretty", action="store_true")
    args = parser.parse_args(argv)
    report = run_benchmarks(include_trigonometry=not args.no_trigonometry,
                            tolerance=args.tolerance, max_nodes=args.max_nodes)
    print(json.dumps(report, ensure_ascii=False, indent=2 if args.pretty else None, allow_nan=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
