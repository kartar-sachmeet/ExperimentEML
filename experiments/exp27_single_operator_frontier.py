"""Bounded single-gate tree enumeration and EML negation meet-in-the-middle."""
from __future__ import annotations

import ast
from functools import cache
import json
from pathlib import Path
import sys

# This experiment must leave the other agents' files alone, including caches.
sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from flint import acb, arb, ctx
import numpy as np

from eml.exact_eval import UNK, exp_exact, leaf_k, log_exact
from eml.keys import value_keys

OPERATORS = {
    "eml": "exp(x)-ln(y)",
    "swap": "exp(y)-ln(x)",
    "lower_branch": "exp(x)+ln(1/y)",
    "reverse": "ln(y)-exp(x)",
    "plus": "exp(x)+ln(y)",
    "neg_plus": "-exp(x)-ln(y)",
    "neg_input": "exp(-x)-ln(y)",
    "neg_input_plus": "exp(-x)+ln(y)",
    "log_neg_input": "exp(x)-ln(-y)",
    "quotient": "exp(x)/ln(y)",
    "inverse_quotient": "ln(y)/exp(x)",
    "product": "exp(x)*ln(y)",
    "complement_product": "exp(x)*(1-ln(y))",
    "difference_exp": "exp(x-y)-ln(y)",
    "exp_sub": "exp(x)-y",
    "log_exp_sub": "ln(exp(x)-y)",
    "exp_log_sub": "exp(x-ln(y))",
    "exp_log_add": "exp(x+ln(y))",
    "sub_log": "x-ln(y)",
    "log_sub": "ln(x)-y",
    "double_log": "ln(x)-ln(y)",
    "scaled_log": "exp(x)-exp(1)*ln(y)",
    "centered": "exp(x)-ln(y)-exp(1)",
    "shifted_log": "exp(x)-ln(y+1)",
    "exp_log": "exp(x)*y-ln(x)",
    "shifted_y": "exp(x)-ln(y)-y+1",
    "interpolated": "exp(x)*(1-y)-ln(1+(x-1)*y)",
}

TARGETS = {
    "e": "exp(1)", "zero": "1-1", "exp": "exp(x)", "ln": "ln(x)",
    "neg": "-x", "inv": "1/x", "sub": "x-y", "add": "x+y", "mul": "x*y",
}
CORE = ("exp", "ln", "neg", "sub", "add", "mul")
# Dyadic values convert exactly in both NumPy and Arb.
STRIP = (
    (0.375+0.75j, 1.125-0.625j), (-1.75+0.375j, 0.625+0.875j),
    (2.375-1.125j, -0.75+0.375j), (-0.625-2.375j, 1.75+0.875j),
    (1.25+0j, 1.5+0j), (0.875+0j, 0.625+0j),
)
WIDE = STRIP[:4] + (
    (1.125+3.9375j, -0.75-4.125j), (-2.0625-4.625j, 0.625+4.625j),
    (-1.25+0j, 1.5+0j), (0.875-3.5j, -0.625+0j),
)
BASIS_LIMIT = 6
LIBRARY_LIMIT = 7
TOL = 2e-9


class Unresolved(ValueError):
    """A log or division could not be certified on its given input."""


def phase(value, k):
    """Use an explicitly tracked integer multiple of pi when available."""
    return np.where((k != UNK) & np.isfinite(value), value.real + 1j * np.pi * k, value)


def float_op(name, a, b=None):
    v, k = a
    if name == "exp":
        result, real = exp_exact(v, k)
        return result, np.where(real, 0, UNK)
    if name == "ln":
        result, kr, amb, _ = log_exact(v, k)
        return np.where(amb | (v == 0), np.nan, result), kr
    if name == "neg":
        kr = np.where(k == UNK, UNK, -k)
        return phase(-v, kr), kr
    w, j = b
    if name in ("add", "sub"):
        sign = 1 if name == "add" else -1
        kr = np.where((k != UNK) & (j != UNK) & (abs(k + sign*j) < UNK),
                      k + sign*j, UNK)
        return phase(v + sign*w, kr), kr
    if name == "mul":
        result = v*w
    else:
        result = v/w
    return result, np.where((k == 0) & (j == 0), 0, UNK)


def ball_op(name, a, b=None):
    v, k = a
    if name == "exp":
        if k is not None:
            return acb((-1 if k % 2 else 1) * v.real.exp()), 0
        return v.exp(), None
    if name == "ln":
        if v.contains(0):
            raise Unresolved("log enclosure contains zero")
        if k == 0:
            negative = v.real < 0
            return acb(abs(v.real).log(), arb.pi() if negative else 0), int(negative)
        if v.imag.contains(0) and not v.real > 0:
            raise Unresolved("log enclosure intersects the unresolved cut")
        return v.log(), None
    if name == "neg":
        return -v, None if k is None else -k
    w, j = b
    if name in ("add", "sub"):
        sign = 1 if name == "add" else -1
        kr = None if k is None or j is None else k + sign*j
        result = v + sign*w
        return (result if kr is None else acb(result.real, kr * arb.pi())), kr
    if name == "div" and w.contains(0):
        raise Unresolved("division enclosure contains zero")
    return (v*w if name == "mul" else v/w), (0 if k == j == 0 else None)


def formula(source, operation, one):
    """Compile the restricted operator grammar once for each numeric backend."""
    binary = {ast.Add: "add", ast.Sub: "sub", ast.Mult: "mul", ast.Div: "div"}

    def compile_node(node):
        if isinstance(node, ast.Name):
            return (lambda x, y: x) if node.id == "x" else (lambda x, y: y)
        if isinstance(node, ast.Constant) and node.value == 1:
            return lambda x, y: one
        if isinstance(node, ast.Call):
            arg = compile_node(node.args[0])
            return lambda x, y: operation(node.func.id, arg(x, y))
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
            arg = compile_node(node.operand)
            return lambda x, y: operation("neg", arg(x, y))
        if isinstance(node, ast.BinOp):
            left, right = compile_node(node.left), compile_node(node.right)
            name = binary[type(node.op)]
            return lambda x, y: operation(name, left(x, y), right(x, y))
        raise ValueError(ast.dump(node))

    return compile_node(ast.parse(source, mode="eval").body)


def pair(a, b):
    return (a, b)


def fmt(tree):
    if isinstance(tree, str):
        return tree
    return f"op({fmt(tree[0])},{fmt(tree[1])})"


def cost(tree):
    return 0 if isinstance(tree, str) else 1 + cost(tree[0]) + cost(tree[1])


def mirror(tree):
    return tree if isinstance(tree, str) else pair(mirror(tree[1]), mirror(tree[0]))


def is_closed(tree):
    return tree == "1" if isinstance(tree, str) else all(map(is_closed, tree))


def certify(operator, tree, target, probes):
    gate = formula(OPERATORS[operator], ball_op, (acb(1), 0))
    goal = formula(TARGETS[target], ball_op, (acb(1), 0))
    upper = arb(0)
    for x, y in probes:
        env = {"1": (acb(1), 0), "x": (acb(x.real, x.imag), 0 if x.imag == 0 else None),
               "y": (acb(y.real, y.imag), 0 if y.imag == 0 else None)}

        @cache
        def evaluate(t):
            return env[t] if isinstance(t, str) else gate(evaluate(t[0]), evaluate(t[1]))

        try:
            residual = evaluate(tree)[0] - goal(env["x"], env["y"])[0]
            bound = abs(residual).upper()
        except (Unresolved, OverflowError):
            return None
        if not bound < arb("1e-55"):
            return None
        if bound > upper:
            upper = bound
    return {"internals": cost(tree), "tree": fmt(tree), "probes": len(probes),
            "residual_upper": str(upper), "grade": "CERTIFIED_ARB_256B",
            "closed_tree": is_closed(tree)}


def approx_equal(values, goal):
    return (abs(values - goal) <= TOL * np.maximum(1, abs(goal))).all(axis=-1)


def scan(operator, leaves, probes, max_cost, detect=()):
    """Extend value-deduplicated libraries by internal count using batched kernels."""
    env = {"1": np.ones(len(probes), complex), "x": np.array(probes)[:, 0],
           "y": np.array(probes)[:, 1]}
    values = np.stack([env[s] for s in leaves])
    library = [(values, leaf_k(values), list(leaves))]
    gate = formula(OPERATORS[operator], float_op, (np.ones(1, complex), np.zeros(1, int)))
    inputs = [(env[s], leaf_k(env[s])) for s in ("x", "y")]
    targets = {name: np.broadcast_to(
        formula(TARGETS[name], float_op, (np.ones(1, complex), np.zeros(1, int)))(
            *inputs)[0], (len(probes),)) for name in detect}
    witnesses = {}
    seen = set()
    attempted = 0
    float_hits = 0
    arb_hits = 0

    for n in range(1, max_cost + 1):
        value_chunks, phase_chunks, trees = [], [], []
        for left_cost in range(n):
            a, ak, at = library[left_cost]
            b, bk, bt = library[n-1-left_cost]
            if not len(a) or not len(b):
                continue
            width = max(1, 65536 // len(b))
            for offset in range(0, len(a), width):
                left = slice(offset, offset + width)
                v, k = gate((a[left, None], ak[left, None]), (b[None], bk[None]))
                v, k = np.broadcast_arrays(v, k)
                attempted += v.shape[0] * v.shape[1]
                rows, cols = np.nonzero((np.isfinite(v) & (abs(v) < 1e100)).all(axis=2))
                v, k = v[rows, cols], k[rows, cols]
                # Inspect every target hit before value dedup can discard its syntax.
                for target, goal in targets.items():
                    for i in np.flatnonzero(approx_equal(v, goal)):
                        float_hits += 1
                        tree = pair(at[offset + rows[i]], bt[cols[i]])
                        certified = certify(operator, tree, target, probes)
                        if certified:
                            arb_hits += 1
                            if target not in witnesses:
                                witnesses[target] = certified
                keep = []
                key_values = value_keys(v, bits=38)
                for i, (key, ks) in enumerate(zip(key_values.tolist(), k.tolist())):
                    key = (key, tuple(ks))
                    if key not in seen:
                        seen.add(key)
                        keep.append(i)
                value_chunks.append(v[keep])
                phase_chunks.append(k[keep])
                trees.extend(pair(at[offset + rows[i]], bt[cols[i]]) for i in keep)
        shape = (0, len(probes))
        library.append((np.concatenate(value_chunks) if value_chunks else np.empty(shape, complex),
                        np.concatenate(phase_chunks) if phase_chunks else np.empty(shape, int),
                        trees))
    return library, witnesses, {"attempted_pairs": attempted, "float_hits": float_hits,
                                "arb_hits": arb_hits, "retained_by_cost": [len(level[2]) for level in library]}


def baseline_trees():
    def exp(x):
        return pair(x, "1")

    def log(x):
        return pair("1", exp(pair("1", x)))

    def sub(x, y):
        return pair(log(x), exp(y))

    e = exp("1")
    ee = exp(e)

    def neg_log(x):
        return pair(log(pair("1", x)), ee)

    def mul(x, y):
        return exp(pair("1", exp(pair(log(pair("1", x)), y))))

    neg = neg_log(exp("x"))
    inv = exp(neg_log("x"))
    neg_one = neg_log(e)
    basis = {"e": e, "zero": pair("1", ee), "exp": exp("x"), "ln": log("x"),
             "neg": neg, "inv": inv, "sub": sub("x", "y"),
             "add": pair("1", exp(pair(log(pair("1", exp("x"))), exp("y")))),
             "mul": mul("x", "y")}
    global_neg = mul(neg_one, "x")
    right_over_left = mul("y", inv)
    add_wide = mul("x", sub(right_over_left, neg_one))
    return basis, global_neg, add_wide


def negation_mitm():
    """Search balanced roots and add up to three nodes along an outer spine."""
    library, _, stats = scan("eml", ("1", "x"), WIDE, LIBRARY_LIMIT)
    x = np.array(WIDE)[:, 0]
    exp_tables, log_tables = [], []
    for v, k, _ in library:
        ev, _ = exp_exact(v, k)
        lv, _, amb, _ = log_exact(v, k)
        exp_tables.append(np.where(abs(ev) < 1000, ev, np.nan))
        valid = (~amb & np.isfinite(lv)).all(axis=1)
        indices = np.flatnonzero(valid)
        order = np.argsort(lv[indices, 0].real)
        indices = indices[order]
        log_tables.append((lv[indices], indices))

    siblings = [(tree, v, k) for vals, phases, trees in library[:3]
                for tree, v, k in zip(trees, vals, phases)]

    def prefixes(goal, remaining, wrappers=()):
        yield goal, wrappers, None
        if not remaining:
            return
        for tree, value, phase_index in siblings:
            weight = 1 + cost(tree)
            if weight > remaining:
                continue
            ex, _ = exp_exact(value, phase_index)
            lg, _, amb, _ = log_exact(value, phase_index)
            if not amb.any():
                rhs = goal + lg
                if np.isfinite(np.log(rhs)).all():
                    # Every sheet shares this real part. Test exp(inner)
                    # directly after the join to cover independent windings.
                    yield np.log(rhs), wrappers + (("left", tree),), rhs
            unr = ex - goal
            if ((unr.imag > -np.pi) & (unr.imag <= np.pi)).all():
                yield from prefixes(np.exp(unr), remaining-weight,
                                    wrappers + (("right", tree),))

    goals = list(prefixes(-x, 3))
    hits = {}
    window_pairs = 0
    vector_hits = 0
    for goal, wrappers, exp_goal in goals:
        wrapper_cost = sum(1 + cost(sibling) for _, sibling in wrappers)
        # Probe zero bounds float rounding in a real-component interval; the
        # subsequent vector test and Arb gate are applied to all rows in it.
        for i, (ev, (_, _, at)) in enumerate(zip(exp_tables, library)):
            for j, ((lv, indices), (_, _, bt)) in enumerate(zip(log_tables, library)):
                n = i + j + 1 + wrapper_cost
                if n >= 16:
                    continue
                desired = ev[:, 0].real - goal[0].real
                tolerance = TOL * (1 + abs(goal[0]) + abs(ev[:, 0].real))
                starts = np.searchsorted(lv[:, 0].real, desired-tolerance)
                ends = np.searchsorted(lv[:, 0].real, desired+tolerance)
                active = np.flatnonzero(np.isfinite(desired) & (ends > starts))
                for row in active:
                    lo, hi = starts[row], ends[row]
                    window_pairs += int(hi-lo)
                    inner = ev[row] - lv[lo:hi]
                    match = (approx_equal(inner, goal) if exp_goal is None
                             else approx_equal(np.exp(inner), exp_goal))
                    for col in indices[lo:hi][match]:
                        vector_hits += 1
                        tree = pair(at[row], bt[col])
                        for side, leaf in reversed(wrappers):
                            tree = pair(tree, leaf) if side == "left" else pair(leaf, tree)
                        if tree not in hits:
                            hits[tree] = certify("eml", tree, "neg", WIDE)

    # Check the branch-sensitive variants directly at the real and wide probes.
    basis, global_neg, _ = baseline_trees()
    return {"library": stats, "window_pairs": window_pairs,
            "distinct_trees_sent_to_arb": len(hits), "vector_hits": vector_hits,
            "inverse_probe_goals": len(goals), "cost_limit": 15,
            "max_child_cost": LIBRARY_LIMIT,
            "coverage": "Lossy branch-tracked float library; root joins with up to three "
                        "extra spine nodes, including siblings of cost at most two. "
                        "At most one left-child inverse, innermost, with all sheets screened. "
                        "Joins skip ambiguous logarithms and exp rows with magnitude >= 1000.",
            "sub16_arb_hits": [hit for hit in hits.values() if hit is not None],
            "strip_witness": certify("eml", basis["neg"], "neg", STRIP),
            "strip_witness_wide": certify("eml", basis["neg"], "neg", WIDE),
            "strip_exact_domain": "x != exp(1) and -pi < Im(x) <= pi",
            "wide_witness": certify("eml", global_neg, "neg", WIDE),
            "wide_exact_domain": "x != 0",
            "prior_repository_interval": [13, 16],
            "new_lower_bound": None}


def main():
    ctx.prec = 256
    candidates = {}
    basis, _, _ = baseline_trees()
    leaderboard = []
    for name, source in OPERATORS.items():
        witnesses, counts = {}, {}
        for leaves, detect in ((("1",), ("e", "zero")),
                               (("1", "x"), tuple(TARGETS)[:6]),
                               (("1", "x", "y"), tuple(TARGETS)[6:])):
            leaf_key = ",".join(leaves)
            _, hits, counts[leaf_key] = scan(name, leaves, STRIP, BASIS_LIMIT, detect)
            for target, hit in hits.items():
                if target not in witnesses:
                    witnesses[target] = hit
        selected = {}
        if name in ("eml", "swap", "lower_branch"):
            for target, tree in basis.items():
                tree = mirror(tree) if name == "swap" else tree
                hit = certify(name, tree, target, STRIP)
                if hit is None:
                    raise RuntimeError(f"reference witness failed: {name} {target} {fmt(tree)}")
                selected[target] = hit
        for target, hit in witnesses.items():
            if target in ("e", "zero") and not hit["closed_tree"]:
                continue
            if target not in selected or hit["internals"] < selected[target]["internals"]:
                selected[target] = hit
        complete = all(target in selected for target in TARGETS)
        candidates[name] = {"operator": source, "search": counts, "search_witnesses": witnesses,
                            "selected": selected,
                            "core_probe_complete": all(target in selected for target in CORE),
                            "all_basis_probe_complete": complete}
        if complete:
            sizes = {target: selected[target]["internals"] for target in TARGETS}
            leaderboard.append({"candidate": name, "internals": sizes, "total": sum(sizes.values())})
        print(name, {target: hit["internals"] for target, hit in selected.items()}, flush=True)
    leaderboard.sort(key=lambda row: row["total"])
    baseline = next(row for row in leaderboard if row["candidate"] == "eml")
    for row in leaderboard:
        row["delta_vs_eml"] = {target: size - baseline["internals"][target]
                               for target, size in row["internals"].items()}
        row["delta_vs_eml"]["total"] = row["total"] - baseline["total"]
    _, neg_wide, add_wide = baseline_trees()
    wide_references = {}
    for name in ("eml", "swap", "lower_branch"):
        wide_references[name] = {}
        for target, tree in (("neg", neg_wide), ("add", add_wide)):
            tree = mirror(tree) if name == "swap" else tree
            passing = [i for i, probe in enumerate(WIDE) if certify(name, tree, target, (probe,))]
            wide_references[name][target] = {
                "internals": cost(tree), "tree": fmt(tree),
                "certified_probe_indices": passing,
                "certificate": certify(name, tree, target, tuple(WIDE[i] for i in passing))
                if passing else None,
            }
    print("Running EML negation meet-in-the-middle", flush=True)
    gap = negation_mitm()
    print("Negation:", {k: gap[k] for k in ("inverse_probe_goals", "window_pairs",
                                           "distinct_trees_sent_to_arb", "sub16_arb_hits")})
    result = {
        "prior_art": "Odrzywołek (2026), arXiv:2603.21852v2, discusses reversing the "
                     "input order, EDL with e, and an operator with -infinity as its terminal. "
                     "The lower-branch candidate is conjugate to EML.",
        "scope": "Ranked by smallest certified probe witnesses found or supplied, in internal "
                 "nodes. Probe certification alone establishes neither universality nor minimality.",
        "branch_policy": "Principal complex logarithm; track exact integer multiples of pi; "
                         "skip unresolved cut arguments in float screening and Arb checks.",
        "strip_probes_xy": [[str(x), str(y)] for x, y in STRIP],
        "wide_probes_xy": [[str(x), str(y)] for x, y in WIDE],
        "basis_limit": BASIS_LIMIT, "arb_precision_bits": ctx.prec, "candidates": candidates,
        "reference_domains": {
            "ln": "x != 0 and x off the negative real cut",
            "neg": "x != exp(1) and -pi < Im(x) <= pi",
            "inv": "x != 0 and Log(x) != exp(1)",
            "sub": "x != 0 and -pi < Im(y) <= pi",
            "add": "for example, real x, y with x != exp(1)",
            "mul": "x, y != 0 and Log(x) != exp(1)",
            "lower_branch": "Conjugate the input conditions for the EML reference trees.",
        },
        "leaderboard": leaderboard, "negation_gap": gap,
        "wide_references": wide_references,
        "formal_results": {
            "grade": "PROVED_LEAN4",
            "file": "lean/EML/SingleOperatorUniversality.lean",
            "swap_transport": ["mirror_gates", "mirror_eval", "mirror_defined"],
            "lower_branch_transport": ["lower_eval", "lower_defined"],
            "negation_witness_sizes": "neg_witness_sizes",
            "exact_negation_strip": "neg_eight_domain",
            "quotient_obstruction": "quotient_no_closed_e",
            "interpolated_unary": ["interpolated_exp", "interpolated_ln",
                                   "interpolated_neg", "interpolated_inv"],
        },
    }
    Path(__file__).with_name("exp27_single_operator_frontier_summary.json").write_text(
        json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    with np.errstate(all="ignore"):
        main()
