"""Higher-Layer Compositional Identity Discovery over EML Macros.

Enumerating raw ``{eml, 1, x, y}`` trees hits a combinatorial wall near size 10
(``AllTrees(9)`` = 5.84M trees, while ``sin^2 x + cos^2 x = 1`` already takes
623 raw EML nodes and addition/inverse laws span 500–5,000+ raw EML nodes).

This module pushes *upward* through the Lean-grounded operator layers
(``eml.compact`` + ``eml.ladder``) instead of enumerating flat EML ASTs:

- **Layer 1 (Arithmetic & Exp/Log):** ``neg, inv, sq, sqrt, exp, ln, add, sub, mul, div``
- **Layer 2 (Hyperbolic):** ``cosh, sinh, tanh, sech, csch, coth``
- **Layer 3 (Trigonometric):** ``cos, sin, tan, sec, csc, cot``
- **Layer 4 (Inverse Trig & Inverse Hyperbolic):** ``arsinh, arctan, arcsin, arccos``

Semantic collision search inside the compact macro algebra takes milliseconds
(keeping one minimal canonical representative per equivalence class to prune
congruence duplicates automatically), then compiles surviving identities down
to pure ``EML(a, b)`` trees and runs EML Stage 3 (``laws.judge`` + ``novelty``
``mod 2πi`` + ``ruler.derivable`` vs ``n<=6`` + ``sectors``) and Stage 4
(100-digit ``exact_eval`` + Arb ``Circuit.evaluate_ball`` enclosures).
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable

import mpmath as mp
import numpy as np

from eml import (
    compact as C,
    discovery_pipeline as DP,
    exact_eval,
    ladder as LD,
    laws,
    novelty,
    ruler,
    sectors,
)
from eml.circuit import Circuit
from eml.keys import value_keys
from eml.lawlib import STRATA, Points
from eml.tree import EML, Leaf, Node, pretty

np_err = lambda: np.errstate(all="ignore")

MACRO_MAX_ABS = 1e8


@dataclass(frozen=True)
class MExpr:
    """Compact layered macro expression."""
    op: str
    args: tuple["MExpr", ...] = ()
    layer: int = 0
    ops: int = 0

    def __str__(self) -> str:
        return format_mexpr(self)


def format_mexpr(e: MExpr) -> str:
    if not e.args:
        return e.op
    if e.op == "add":
        return f"({format_mexpr(e.args[0])} + {format_mexpr(e.args[1])})"
    if e.op == "sub":
        return f"({format_mexpr(e.args[0])} - {format_mexpr(e.args[1])})"
    if e.op == "mul":
        return f"({format_mexpr(e.args[0])} * {format_mexpr(e.args[1])})"
    if e.op == "div":
        return f"({format_mexpr(e.args[0])} / {format_mexpr(e.args[1])})"
    if e.op == "sq":
        return f"{format_mexpr(e.args[0])}^2"
    if e.op == "inv":
        return f"(1/{format_mexpr(e.args[0])})"
    if e.op == "neg":
        return f"-({format_mexpr(e.args[0])})"
    return f"{e.op}({', '.join(format_mexpr(a) for a in e.args)})"


ATOM_BUILDERS: dict[str, Callable[[], Node]] = {
    "1": lambda: Leaf(0),
    "2": C.two_nine_tree,
    "i": C.i_compact_tree,
    "pi": C.pi_compact_tree,
    "pi/2": LD.half_pi,
    "e": C.e_tree,
    "x": lambda: Leaf(1),
    "y": lambda: Leaf(2),
}

UNARY_SPECS: tuple[tuple[str, int, Callable[[Node], Node]], ...] = (
    # (name, layer, eml_builder)
    ("neg", 1, C.neg_global_tree),
    ("inv", 1, C.reciprocal_tree),
    ("sq", 1, C.square_tree),
    ("sqrt", 1, LD.sqrt_pos),
    ("exp", 1, LD.E),
    ("ln", 1, C.ln_tree),
    ("cosh", 2, C.cosh_tree),
    ("sinh", 2, C.sinh_tree),
    ("tanh", 2, C.tanh_tree),
    ("sech", 2, lambda a: C.reciprocal_tree(C.cosh_tree(a))),
    ("csch", 2, lambda a: C.reciprocal_tree(C.sinh_tree(a))),
    ("coth", 2, lambda a: C.div_tree(C.cosh_tree(a), C.sinh_tree(a))),
    ("cos", 3, LD.cos_z),
    ("sin", 3, LD.sin_z),
    ("tan", 3, LD.tan_z),
    ("sec", 3, LD.sec_z),
    ("csc", 3, LD.csc_z),
    ("cot", 3, LD.cot_z),
    ("arsinh", 4, LD.arsinh),
    ("arctan", 4, LD.arctan),
    ("arcsin", 4, LD.arcsin),
    ("arccos", 4, LD.arccos),
)

BINARY_SPECS: tuple[tuple[str, int, Callable[[Node, Node], Node]], ...] = (
    ("add", 1, LD.add_total),
    ("sub", 1, LD.sub_total),
    ("mul", 1, C.mul_tree),
    ("div", 1, C.div_tree),
)

TRANSCENDENTAL_OPS = frozenset({
    "sqrt", "exp", "ln",
    "cosh", "sinh", "tanh", "sech", "csch", "coth",
    "cos", "sin", "tan", "sec", "csc", "cot",
    "arsinh", "arctan", "arcsin", "arccos",
})

COMMUTATIVE_OPS = frozenset({"add", "mul"})

_UNARY_BY_NAME = {name: fn for name, _, fn in UNARY_SPECS}
_BINARY_BY_NAME = {name: fn for name, _, fn in BINARY_SPECS}
_OP_LAYER = {name: lyr for name, lyr, _ in (*UNARY_SPECS, *BINARY_SPECS)}


def mk(op: str, *args: MExpr) -> MExpr:
    if not args:
        return MExpr(op, (), layer=0, ops=0)
    if op in COMMUTATIVE_OPS and len(args) == 2 and repr_key(args[0]) > repr_key(args[1]):
        args = (args[1], args[0])
    lyr = max([_OP_LAYER[op], *(a.layer for a in args)])
    ops = 1 + sum(a.ops for a in args)
    return MExpr(op, args, layer=lyr, ops=ops)


def repr_key(e: MExpr) -> tuple:
    if not e.args:
        return (0, e.op)
    return (e.ops, e.layer, e.op, tuple(repr_key(a) for a in e.args))


def has_transcendental(e: MExpr) -> bool:
    if e.op in TRANSCENDENTAL_OPS:
        return True
    return any(has_transcendental(a) for a in e.args)


def has_var_mexpr(e: MExpr) -> bool:
    if not e.args:
        return e.op in ("x", "y")
    return any(has_var_mexpr(a) for a in e.args)


def compile_to_eml(e: MExpr, memo: dict[MExpr, Node] | None = None) -> Node:
    """Compile a higher-layer ``MExpr`` into a pure EML ``Node`` AST (sharing DAG subtrees)."""
    memo = {} if memo is None else memo
    if e in memo:
        return memo[e]
    if not e.args:
        node = ATOM_BUILDERS[e.op]()
    elif len(e.args) == 1:
        node = _UNARY_BY_NAME[e.op](compile_to_eml(e.args[0], memo))
    else:
        node = _BINARY_BY_NAME[e.op](compile_to_eml(e.args[0], memo), compile_to_eml(e.args[1], memo))
    memo[e] = node
    return node


def eml_tree_stats(root: Node, tree_cap: int = 35_000) -> tuple[int, int | None]:
    """Return ``(dag_internal_count, tree_internal_count_or_None_if_over_cap)``."""
    seen_dag: set[int] = set()
    stack = [root]
    while stack:
        u = stack.pop()
        if isinstance(u, Leaf) or id(u) in seen_dag:
            continue
        seen_dag.add(id(u))
        stack.append(u.left)
        stack.append(u.right)
    dag_n = len(seen_dag)

    # Iterative tree count with early abort
    cnt = 0
    t_stack = [root]
    while t_stack:
        u = t_stack.pop()
        if isinstance(u, EML):
            cnt += 1
            if cnt > tree_cap:
                return dag_n, None
            t_stack.append(u.left)
            t_stack.append(u.right)
    return dag_n, cnt


# ------------------------------------------------------------------ Fast Vector Evaluator

def _eval_np_unary(op: str, a: np.ndarray) -> np.ndarray:
    if op == "neg":
        return -a
    if op == "inv":
        return 1.0 / a
    if op == "sq":
        return a * a
    if op == "sqrt":
        return np.sqrt(a)
    if op == "exp":
        return np.exp(np.where(a.real < 80.0, a, np.nan + 0j))
    if op == "ln":
        return np.log(a)
    if op == "cosh":
        return np.cosh(np.where(np.abs(a.real) < 60.0, a, np.nan + 0j))
    if op == "sinh":
        return np.sinh(np.where(np.abs(a.real) < 60.0, a, np.nan + 0j))
    if op == "tanh":
        return np.tanh(a)
    if op == "sech":
        return 1.0 / np.cosh(np.where(np.abs(a.real) < 60.0, a, np.nan + 0j))
    if op == "csch":
        return 1.0 / np.sinh(np.where(np.abs(a.real) < 60.0, a, np.nan + 0j))
    if op == "coth":
        return 1.0 / np.tanh(a)
    if op == "cos":
        return np.cos(np.where(np.abs(a.imag) < 60.0, a, np.nan + 0j))
    if op == "sin":
        return np.sin(np.where(np.abs(a.imag) < 60.0, a, np.nan + 0j))
    if op == "tan":
        return np.tan(np.where(np.abs(a.imag) < 60.0, a, np.nan + 0j))
    if op == "sec":
        return 1.0 / np.cos(np.where(np.abs(a.imag) < 60.0, a, np.nan + 0j))
    if op == "csc":
        return 1.0 / np.sin(np.where(np.abs(a.imag) < 60.0, a, np.nan + 0j))
    if op == "cot":
        return 1.0 / np.tan(np.where(np.abs(a.imag) < 60.0, a, np.nan + 0j))
    if op == "arsinh":
        return np.arcsinh(a)
    if op == "arctan":
        return np.arctan(a)
    if op == "arcsin":
        return np.arcsin(a)
    if op == "arccos":
        return np.arccos(a)
    raise KeyError(op)


def _eval_np_binary(op: str, a: np.ndarray, b: np.ndarray) -> np.ndarray:
    if op == "add":
        return a + b
    if op == "sub":
        return a - b
    if op == "mul":
        return a * b
    if op == "div":
        return a / b
    raise KeyError(op)


def eval_mexpr_np(e: MExpr, x: np.ndarray, y: np.ndarray, cache: dict[MExpr, np.ndarray] | None = None) -> np.ndarray:
    if cache is not None and e in cache:
        return cache[e]
    with np_err():
        if not e.args:
            if e.op == "1":
                res = np.ones_like(x, dtype=np.complex128)
            elif e.op == "2":
                res = np.full_like(x, 2.0 + 0j, dtype=np.complex128)
            elif e.op == "i":
                res = np.full_like(x, 1j, dtype=np.complex128)
            elif e.op == "pi":
                res = np.full_like(x, np.pi + 0j, dtype=np.complex128)
            elif e.op == "pi/2":
                res = np.full_like(x, 0.5 * np.pi + 0j, dtype=np.complex128)
            elif e.op == "e":
                res = np.full_like(x, np.e + 0j, dtype=np.complex128)
            elif e.op == "x":
                res = x.astype(np.complex128, copy=False)
            elif e.op == "y":
                res = y.astype(np.complex128, copy=False)
            else:
                raise KeyError(e.op)
        elif len(e.args) == 1:
            a = eval_mexpr_np(e.args[0], x, y, cache)
            res = _eval_np_unary(e.op, a)
        else:
            a = eval_mexpr_np(e.args[0], x, y, cache)
            b = eval_mexpr_np(e.args[1], x, y, cache)
            res = _eval_np_binary(e.op, a, b)
        res = np.where(np.isfinite(res) & (np.abs(res) < MACRO_MAX_ABS), res, np.nan + 0j)
    if cache is not None:
        cache[e] = res
    return res


def _build_probe_grid() -> tuple[np.ndarray, np.ndarray, dict[str, slice]]:
    """Multi-stratum complex probes with slices for generic, strip, pos_real, and held-out."""
    pts = Points.default()
    parts_x, parts_y, slices = [], [], {}
    offset = 0
    for st in ("generic", "strip", "pos_real"):
        cols = pts.cols([st])[:6]
        n = len(cols)
        parts_x.append(pts.x[cols])
        parts_y.append(pts.y[cols])
        slices[st] = slice(offset, offset + n)
        offset += n
    # Held-out complex + real verification points (never identical to generic)
    rng = np.random.default_rng(2026)
    hx = np.concatenate([
        rng.uniform(0.25, 1.45, 4) + 1j * rng.uniform(0.25, 1.45, 4),
        rng.uniform(0.25, 1.35, 4) + 0j,
    ])
    hy = np.concatenate([
        rng.uniform(0.25, 1.45, 4) + 1j * rng.uniform(-1.35, -0.25, 4),
        rng.uniform(0.35, 1.55, 4) + 0j,
    ])
    parts_x.append(hx)
    parts_y.append(hy)
    slices["hold_c"] = slice(offset, offset + 4)
    slices["hold_r"] = slice(offset + 4, offset + 8)
    return np.concatenate(parts_x), np.concatenate(parts_y), slices


def _stratum_signature(vals: np.ndarray, sl: slice) -> bytes | None:
    sub = vals[sl]
    if not np.all(np.isfinite(sub)):
        return None
    # Key each point with 30-bit relative quantization (~3e-10 tolerance)
    return value_keys(sub, bits=30).tobytes()


def _quick_macro_filter(lhs_v: np.ndarray, rhs_v: np.ndarray, slices: dict[str, slice]) -> str | None:
    """Return holding domain hint (``generic``, ``strip``, ``pos_real``) if two macro
    expressions agree cleanly across probes + held-out points in that region."""
    gen_ok = np.all(np.isfinite(lhs_v[slices["generic"]])) and np.all(np.isfinite(rhs_v[slices["generic"]]))
    if gen_ok:
        a = np.concatenate([lhs_v[slices["generic"]], lhs_v[slices["hold_c"]]])
        b = np.concatenate([rhs_v[slices["generic"]], rhs_v[slices["hold_c"]]])
        if np.all(np.isfinite(a)) and np.all(np.isfinite(b)):
            err = np.abs(a - b) / np.maximum(1.0, np.maximum(np.abs(a), np.abs(b)))
            if float(np.max(err)) < 1e-8:
                return "generic"
    st_ok = np.all(np.isfinite(lhs_v[slices["strip"]])) and np.all(np.isfinite(rhs_v[slices["strip"]]))
    if st_ok:
        a, b = lhs_v[slices["strip"]], rhs_v[slices["strip"]]
        err = np.abs(a - b) / np.maximum(1.0, np.maximum(np.abs(a), np.abs(b)))
        if float(np.max(err)) < 1e-8:
            return "strip"
    pr_ok = np.all(np.isfinite(lhs_v[slices["pos_real"]])) and np.all(np.isfinite(rhs_v[slices["pos_real"]]))
    if pr_ok:
        a = np.concatenate([lhs_v[slices["pos_real"]], lhs_v[slices["hold_r"]]])
        b = np.concatenate([rhs_v[slices["pos_real"]], rhs_v[slices["hold_r"]]])
        if np.all(np.isfinite(a)) and np.all(np.isfinite(b)):
            err = np.abs(a - b) / np.maximum(1.0, np.maximum(np.abs(a), np.abs(b)))
            if float(np.max(err)) < 1e-8:
                return "pos_real"
    return None


def _vars_present(e: MExpr) -> tuple[bool, bool]:
    if not e.args:
        return e.op == "x", e.op == "y"
    hx = hy = False
    for a in e.args:
        ax, ay = _vars_present(a)
        hx = hx or ax
        hy = hy or ay
    return hx, hy


def _is_trivial_inverse_pair(lhs: MExpr, rhs: MExpr, vals_cache: dict[MExpr, np.ndarray] | None = None) -> bool:
    """Filter trivial tautologies like neg(neg(x))=x, inv(inv(x))=x, exp(ln(x))=x, 1*A=A, A/1=A, A+0=A."""
    if not lhs.args and not rhs.args:
        return True
    trivial_pairs = {("neg", "neg"), ("inv", "inv"), ("exp", "ln"), ("ln", "exp")}
    if len(lhs.args) == 1 and len(lhs.args[0].args) == 1:
        if (lhs.op, lhs.args[0].op) in trivial_pairs and lhs.args[0].args[0] == rhs:
            return True
    if lhs.op in ("sub", "div") and len(lhs.args) == 2 and lhs.args[0] == lhs.args[1]:
        return True
    if lhs.op in ("add", "mul", "sub", "div", "neg", "inv", "sq") and not has_transcendental(lhs) and not has_transcendental(rhs):
        return True
    # Filter x * 1 = x, x / 1 = x, x +- 0 = x (even when 0/1 is hidden in cos(pi/2), ln(1), etc.)
    if lhs.op in ("mul", "div", "add", "sub") and len(lhs.args) == 2:
        a, b = lhs.args
        for other, partner in ((a, b), (b, a)):
            if partner == rhs and not has_var_mexpr(other):
                if lhs.op in ("mul", "div") and vals_cache and other in vals_cache:
                    v = vals_cache[other]
                    if np.all(np.isfinite(v)) and float(np.max(np.abs(v - 1.0))) < 1e-9:
                        return True
                if lhs.op in ("add", "sub") and vals_cache and other in vals_cache:
                    v = vals_cache[other]
                    if np.all(np.isfinite(v)) and float(np.max(np.abs(v))) < 1e-9:
                        return True
        if a.op == "1" and lhs.op == "mul" and b == rhs:
            return True
        if b.op == "1" and lhs.op in ("mul", "div") and a == rhs:
            return True
    return False


def _filter_non_redundant(
    candidates: list[dict[str, Any]],
    limit: int = 80,
) -> list[dict[str, Any]]:
    """Deduplicate derived wrapper identities ``f(A) = f(B)`` when ``A = B``
    was already found at lower cost, and keep a balanced diverse set across layers."""
    dom_rank = {"generic": 0, "strip": 1, "pos_real": 2}
    # Sort targeted + broad-domain + minimal-ops + higher-layer first
    ordered = sorted(
        candidates,
        key=lambda c: (
            0 if c["origin"] == "layer_targeted" else 1,
            dom_rank.get(c["domain_hint"], 9),
            c["macro_ops"],
            -c["layer"],
            c["lhs_str"],
        ),
    )

    known_pairs: set[tuple[MExpr, MExpr]] = set()
    kept: list[dict[str, Any]] = []
    seen_lhs: set[MExpr] = set()

    def _is_wrapper_of_known(a: MExpr, b: MExpr) -> bool:
        if len(a.args) == 1 and len(b.args) == 1 and a.op == b.op:
            x0, y0 = a.args[0], b.args[0]
            if (x0, y0) in known_pairs or (y0, x0) in known_pairs:
                return True
        if len(a.args) == 2 and len(b.args) == 2 and a.op == b.op:
            for k in (0, 1):
                if a.args[1 - k] == b.args[1 - k]:
                    x0, y0 = a.args[k], b.args[k]
                    if (x0, y0) in known_pairs or (y0, x0) in known_pairs:
                        return True
        return False

    for c in ordered:
        lhs, rhs = c["lhs_expr"], c["rhs_expr"]
        if _is_wrapper_of_known(lhs, rhs):
            continue
        known_pairs.add((lhs, rhs))
        # Avoid spamming multiple trivial rewrites of the exact same lhs
        if c["origin"] != "layer_targeted" and lhs in seen_lhs:
            continue
        seen_lhs.add(lhs)
        kept.append(c)
        if len(kept) >= limit:
            break
    return kept


# ------------------------------------------------------------------ Higher-Layer Identity Mining

def mine_layer_identities(
    *,
    max_layer: int = 4,
    univariate_ops: int = 3,
    bivariate_ops: int = 2,
    include_bivariate: bool = True,
    max_terms_per_step: int = 320,
    compile_limit: int = 80,
    max_raw_eml_nodes: int = 12_000,
) -> dict[str, Any]:
    """Systematically mine non-trivial mathematical identities across compositional
    higher layers (Arithmetic/Exp -> Hyperbolic -> Trig -> Inverse Trig/Hyperbolic).

    Separates univariate search (up to ``univariate_ops``) from bivariate search
    (up to ``bivariate_ops`` plus structural addition/double-angle templates),
    maintaining one canonical minimal representative per semantic signature class
    to prevent combinatorial blowup, then compiles the top diverse non-redundant
    survivors down to pure ``EML(a, b)`` ASTs.
    """
    px, py, slices = _build_probe_grid()
    eval_cache: dict[MExpr, np.ndarray] = {}
    candidates: list[dict[str, Any]] = []
    mod2pi_cands: list[dict[str, Any]] = []
    seen_pairs: set[tuple[tuple, tuple]] = set()
    seen_mod2pi_pairs: set[tuple[tuple, tuple]] = set()
    unary_pool = [(nm, lyr) for nm, lyr, _ in UNARY_SPECS if lyr <= max_layer]

    total_classes = 0
    exp_reps: dict[tuple[str, bytes], MExpr] = {}

    def _exp_stratum_sig(vals: np.ndarray, sl: slice) -> bytes | None:
        sub = vals[sl]
        if not np.all(np.isfinite(sub)):
            return None
        with np_err():
            ev = np.exp(np.where(np.abs(sub.real) < 60.0, sub, np.nan + 0j))
        if not np.all(np.isfinite(ev)):
            return None
        return value_keys(ev, bits=28).tobytes()

    def _check_mod2pi_pair(lhs: MExpr, rhs: MExpr, vals_l: np.ndarray, vals_r: np.ndarray, origin: str) -> None:
        if lhs == rhs or not has_var_mexpr(lhs) or not (has_transcendental(lhs) or has_transcendental(rhs)):
            return
        if _is_trivial_inverse_pair(lhs, rhs, eval_cache):
            return
        pk = (repr_key(lhs), repr_key(rhs))
        if pk in seen_pairs or pk in seen_mod2pi_pairs:
            return
        # Check across available strata if exp(lhs) == exp(rhs) and nonzero integer k exists
        best_dom = None
        k_vals: set[int] = set()
        for st in ("generic", "strip", "pos_real"):
            sl = slices[st]
            vl, vr = vals_l[sl], vals_r[sl]
            if not (np.all(np.isfinite(vl)) and np.all(np.isfinite(vr))):
                continue
            d = vl - vr
            k = np.round(d.imag / (2.0 * np.pi))
            rem = np.abs(d - 2j * np.pi * k) / np.maximum(1.0, np.maximum(np.abs(vl), np.abs(vr)))
            if float(np.max(rem)) < 1e-8:
                best_dom = best_dom or st
                k_vals.update(int(x) for x in k)
        if best_dom is None or not (k_vals - {0}):
            return
        seen_mod2pi_pairs.add(pk)
        mod2pi_cands.append({
            "lhs_expr": lhs,
            "rhs_expr": rhs,
            "lhs_str": format_mexpr(lhs),
            "rhs_str": format_mexpr(rhs),
            "layer": max(lhs.layer, rhs.layer),
            "macro_ops": lhs.ops + rhs.ops,
            "domain_hint": best_dom,
            "macro_k_set": sorted(k_vals),
            "origin": origin,
        })

    def _run_pool(atom_names: tuple[str, ...], max_ops: int, origin_prefix: str,
                  shared_reps: dict[tuple[str, bytes], MExpr], shared_seen: set[MExpr],
                  require_xy: bool = False) -> list[MExpr]:
        all_reps: list[MExpr] = []

        def _is_const_zero_or_one(e: MExpr) -> tuple[bool, bool]:
            if has_var_mexpr(e) or e not in eval_cache:
                return False, False
            v = eval_cache[e]
            if not np.all(np.isfinite(v)):
                return False, False
            return bool(np.max(np.abs(v)) < 1e-9), bool(np.max(np.abs(v - 1.0)) < 1e-9)

        def _register(expr: MExpr, origin: str) -> None:
            if expr in shared_seen:
                return
            shared_seen.add(expr)
            vals = eval_mexpr_np(expr, px, py, eval_cache)
            if not np.any(np.isfinite(vals)):
                return

            sigs: list[tuple[str, bytes]] = []
            for st in ("generic", "strip", "pos_real"):
                s = _stratum_signature(vals, slices[st])
                if s is not None:
                    sigs.append((st, s))
            if not sigs:
                return

            # Collide in order of widest domain first
            hit_rhs: MExpr | None = None
            for sk in sigs:
                if sk in shared_reps:
                    hit_rhs = shared_reps[sk]
                    break

            if hit_rhs is not None:
                lhs, rhs = (expr, hit_rhs) if repr_key(expr) >= repr_key(hit_rhs) else (hit_rhs, expr)
                if require_xy:
                    lx, ly = _vars_present(lhs)
                    rx, ry = _vars_present(rhs)
                    if not ((lx and ly) or (rx and ry)):
                        return
                if lhs != rhs and has_var_mexpr(lhs) and (has_transcendental(lhs) or has_transcendental(rhs)):
                    if not _is_trivial_inverse_pair(lhs, rhs, eval_cache):
                        vals_r = eval_mexpr_np(rhs, px, py, eval_cache)
                        dom = _quick_macro_filter(
                            eval_mexpr_np(lhs, px, py, eval_cache), vals_r, slices
                        )
                        if dom is not None:
                            pk = (repr_key(lhs), repr_key(rhs))
                            if pk not in seen_pairs:
                                seen_pairs.add(pk)
                                candidates.append({
                                    "lhs_expr": lhs,
                                    "rhs_expr": rhs,
                                    "lhs_str": format_mexpr(lhs),
                                    "rhs_str": format_mexpr(rhs),
                                    "layer": max(lhs.layer, rhs.layer),
                                    "macro_ops": lhs.ops + rhs.ops,
                                    "domain_hint": dom,
                                    "origin": origin,
                                })
                return

            # Also check exp(expr) collisions (identities modulo 2*pi*i)
            esigs = [(st, _exp_stratum_sig(vals, slices[st])) for st in ("generic", "strip", "pos_real")]
            esigs = [(st, s) for st, s in esigs if s is not None]
            for esk in esigs:
                if esk in exp_reps:
                    ehit = exp_reps[esk]
                    lhs, rhs = (expr, ehit) if repr_key(expr) >= repr_key(ehit) else (ehit, expr)
                    if require_xy:
                        lx, ly = _vars_present(lhs)
                        rx, ry = _vars_present(rhs)
                        if not ((lx and ly) or (rx and ry)):
                            continue
                    _check_mod2pi_pair(
                        lhs, rhs,
                        eval_mexpr_np(lhs, px, py, eval_cache),
                        eval_mexpr_np(rhs, px, py, eval_cache),
                        f"{origin}_mod2pi",
                    )
                    break

            for sk in sigs:
                shared_reps[sk] = expr
            for esk in esigs:
                exp_reps.setdefault(esk, expr)
            all_reps.append(expr)

        for a in atom_names:
            _register(mk(a), origin_prefix)

        prev_frontier = list(all_reps)
        for cur_ops in range(1, max_ops + 1):
            new_cands: list[MExpr] = []
            for child in prev_frontier:
                if child.ops != cur_ops - 1:
                    continue
                for un_op, _ in unary_pool:
                    new_cands.append(mk(un_op, child))

            snap = [r for r in all_reps if r.ops <= cur_ops - 1][:max_terms_per_step]
            for a in snap:
                rem = cur_ops - 1 - a.ops
                az, ao = _is_const_zero_or_one(a)
                for b in snap:
                    if b.ops != rem:
                        continue
                    if cur_ops > 2 and not (has_transcendental(a) or has_transcendental(b)):
                        continue
                    bz, bo = _is_const_zero_or_one(b)
                    for bin_op, _, _ in BINARY_SPECS:
                        if bin_op in COMMUTATIVE_OPS and repr_key(a) > repr_key(b):
                            continue
                        if bin_op in ("sub", "div") and a == b:
                            continue
                        if bin_op == "add" and (az or bz):
                            continue
                        if bin_op == "sub" and (az or bz):
                            continue
                        if bin_op == "mul" and (ao or bo or az or bz):
                            continue
                        if bin_op == "div" and (bo or az or bz):
                            continue
                        new_cands.append(mk(bin_op, a, b))

            before = len(all_reps)
            for cand in new_cands:
                _register(cand, f"{origin_prefix}_ops{cur_ops}")
            prev_frontier = all_reps[before:before + max_terms_per_step]

        return all_reps

    reps_map: dict[tuple[str, bytes], MExpr] = {}
    seen_all: set[MExpr] = set()

    # Phase 1: Clean univariate higher-layer discovery
    u_reps = _run_pool(("1", "2", "i", "pi/2", "x"), univariate_ops, "uni", reps_map, seen_all)
    total_classes += len(u_reps)

    # Phase 2: Bivariate higher-layer discovery (strictly two-variable (x, y) laws)
    if include_bivariate and bivariate_ops >= 1:
        b_reps = _run_pool(("1", "2", "i", "x", "y"), bivariate_ops, "bi", reps_map, seen_all, require_xy=True)
        total_classes += len(b_reps)

    # Phase 3: Targeted cross-layer, double-angle, inverse, & addition-formula closure
    def _register_targeted(expr: MExpr) -> None:
        if expr in seen_all:
            return
        seen_all.add(expr)
        vals = eval_mexpr_np(expr, px, py, eval_cache)
        sigs = [(st, _stratum_signature(vals, slices[st])) for st in ("generic", "strip", "pos_real")]
        sigs = [(st, s) for st, s in sigs if s is not None]
        if not sigs:
            return
        hit = None
        for sk in sigs:
            if sk in reps_map:
                hit = reps_map[sk]
                break
        if hit is not None:
            lhs, rhs = (expr, hit) if repr_key(expr) >= repr_key(hit) else (hit, expr)
            if lhs != rhs and has_var_mexpr(lhs) and (has_transcendental(lhs) or has_transcendental(rhs)):
                if not _is_trivial_inverse_pair(lhs, rhs):
                    dom = _quick_macro_filter(vals, eval_mexpr_np(rhs if lhs is expr else lhs, px, py, eval_cache), slices)
                    if dom is not None:
                        pk = (repr_key(lhs), repr_key(rhs))
                        if pk not in seen_pairs:
                            seen_pairs.add(pk)
                            candidates.append({
                                "lhs_expr": lhs,
                                "rhs_expr": rhs,
                                "lhs_str": format_mexpr(lhs),
                                "rhs_str": format_mexpr(rhs),
                                "layer": max(lhs.layer, rhs.layer),
                                "macro_ops": lhs.ops + rhs.ops,
                                "domain_hint": dom,
                                "origin": "layer_targeted",
                            })
            return
        for sk in sigs:
            reps_map[sk] = expr

    x = mk("x")
    y = mk("y")
    two_x = mk("mul", mk("2"), x)
    ix = mk("mul", mk("i"), x)
    x_plus_y = mk("add", x, y)
    x_minus_y = mk("sub", x, y)
    targeted: list[MExpr] = []

    if max_layer >= 2:
        targeted += [
            mk("sub", mk("sq", mk("cosh", x)), mk("sq", mk("sinh", x))),
            mk("add", mk("sq", mk("tanh", x)), mk("sq", mk("sech", x))),
            mk("sub", mk("sq", mk("coth", x)), mk("sq", mk("csch", x))),
            mk("sinh", two_x),
            mk("mul", mk("2"), mk("mul", mk("sinh", x), mk("cosh", x))),
            mk("cosh", two_x),
            mk("add", mk("sq", mk("cosh", x)), mk("sq", mk("sinh", x))),
            mk("tanh", two_x),
            mk("div", mk("mul", mk("2"), mk("tanh", x)), mk("add", mk("1"), mk("sq", mk("tanh", x)))),
            mk("add", mk("cosh", x), mk("sinh", x)),
            mk("sub", mk("cosh", x), mk("sinh", x)),
        ]
    if max_layer >= 3:
        targeted += [
            mk("add", mk("sq", mk("sin", x)), mk("sq", mk("cos", x))),
            mk("sub", mk("sq", mk("sec", x)), mk("sq", mk("tan", x))),
            mk("sub", mk("sq", mk("csc", x)), mk("sq", mk("cot", x))),
            mk("sin", two_x),
            mk("mul", mk("2"), mk("mul", mk("sin", x), mk("cos", x))),
            mk("cos", two_x),
            mk("sub", mk("sq", mk("cos", x)), mk("sq", mk("sin", x))),
            mk("sub", mk("1"), mk("mul", mk("2"), mk("sq", mk("sin", x)))),
            mk("cos", ix),
            mk("sin", ix),
            mk("mul", mk("i"), mk("sinh", x)),
            mk("tan", ix),
            mk("mul", mk("i"), mk("tanh", x)),
            mk("add", mk("cos", x), mk("mul", mk("i"), mk("sin", x))),
            mk("exp", ix),
        ]
    if max_layer >= 4:
        targeted += [
            mk("sin", mk("arcsin", x)),
            mk("cos", mk("arccos", x)),
            mk("tan", mk("arctan", x)),
            mk("sinh", mk("arsinh", x)),
            mk("add", mk("arcsin", x), mk("arccos", x)),
            mk("add", mk("arctan", x), mk("arctan", mk("inv", x))),
            mk("ln", mk("add", x, mk("sqrt", mk("add", mk("1"), mk("sq", x))))),
            mk("cos", mk("arcsin", x)),
            mk("sqrt", mk("sub", mk("1"), mk("sq", x))),
            mk("sec", mk("arctan", x)),
            mk("sqrt", mk("add", mk("1"), mk("sq", x))),
        ]
    if include_bivariate:
        targeted += [
            mk("exp", x_plus_y),
            mk("mul", mk("exp", x), mk("exp", y)),
            mk("ln", mk("mul", x, y)),
            mk("add", mk("ln", x), mk("ln", y)),
            mk("ln", mk("div", x, y)),
            mk("sub", mk("ln", x), mk("ln", y)),
        ]
        if max_layer >= 2:
            targeted += [
                mk("sinh", x_plus_y),
                mk("add", mk("mul", mk("sinh", x), mk("cosh", y)), mk("mul", mk("cosh", x), mk("sinh", y))),
                mk("cosh", x_plus_y),
                mk("add", mk("mul", mk("cosh", x), mk("cosh", y)), mk("mul", mk("sinh", x), mk("sinh", y))),
                mk("cosh", x_minus_y),
                mk("sub", mk("mul", mk("cosh", x), mk("cosh", y)), mk("mul", mk("sinh", x), mk("sinh", y))),
            ]
        if max_layer >= 3:
            targeted += [
                mk("sin", x_plus_y),
                mk("add", mk("mul", mk("sin", x), mk("cos", y)), mk("mul", mk("cos", x), mk("sin", y))),
                mk("cos", x_plus_y),
                mk("sub", mk("mul", mk("cos", x), mk("cos", y)), mk("mul", mk("sin", x), mk("sin", y))),
                mk("cos", x_minus_y),
                mk("add", mk("mul", mk("cos", x), mk("cos", y)), mk("mul", mk("sin", x), mk("sin", y))),
                mk("tan", x_plus_y),
                mk("div", mk("add", mk("tan", x), mk("tan", y)), mk("sub", mk("1"), mk("mul", mk("tan", x), mk("tan", y)))),
            ]

    for cand in targeted:
        _register_targeted(cand)

    total_explored = len(seen_all)
    filtered_cands = _filter_non_redundant(candidates, limit=compile_limit)
    filtered_mod2pi = _filter_non_redundant(mod2pi_cands, limit=max(30, compile_limit // 2))

    def _compile_list(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
        out_c: list[dict[str, Any]] = []
        for c in items:
            memo: dict[MExpr, Node] = {}
            lhs_node = compile_to_eml(c["lhs_expr"], memo)
            rhs_node = compile_to_eml(c["rhs_expr"], memo)
            ldag, ltree = eml_tree_stats(lhs_node, tree_cap=max_raw_eml_nodes)
            rdag, rtree = eml_tree_stats(rhs_node, tree_cap=max_raw_eml_nodes)
            if ltree is None or rtree is None:
                continue
            out_c.append({
                **c,
                "lhs_eml": lhs_node,
                "rhs_eml": rhs_node,
                "lhs_dag": ldag,
                "rhs_dag": rdag,
                "lhs_tree_size": ltree,
                "rhs_tree_size": rtree,
            })
        return out_c

    compiled = _compile_list(filtered_cands)
    compiled_mod2pi = _compile_list(filtered_mod2pi)

    return {
        "terms_explored": total_explored,
        "distinct_classes": total_classes,
        "raw_candidates": len(candidates),
        "raw_mod2pi_candidates": len(mod2pi_cands),
        "selected_non_redundant": len(filtered_cands),
        "compiled": compiled,
        "compiled_mod2pi": compiled_mod2pi,
    }


def inspect_eml_mod2pi(lhs: Node, rhs: Node, pts: Points) -> dict[str, Any]:
    """Check directly on the compiled EML AST whether ``lhs - rhs in 2πi·Z``
    across all evaluable main+held-out probes of ``STRATA``, and return observed
    integer winding numbers ``k`` per stratum."""
    from eml.lawlib import vec_eval

    lv = vec_eval(lhs, pts.x, pts.y, z=pts.z)
    rv = vec_eval(rhs, pts.x, pts.y, z=pts.z)
    all_k: set[int] = set()
    strata_k: dict[str, list[int]] = {}
    exact_strata: list[str] = []
    shifted_strata: list[str] = []
    any_eval = False

    for s in STRATA:
        cols = np.concatenate([pts.cols([s]), pts.cols([s], "hold")])
        ev = ~(lv[2][cols] | lv[3][cols] | rv[2][cols] | rv[3][cols])
        if not ev.any():
            continue
        any_eval = True
        a = lv[0][cols[ev]]
        b = rv[0][cols[ev]]
        d = a - b
        n = np.round(d.imag / (2.0 * np.pi))
        rel = np.abs(d - 2j * np.pi * n) / np.maximum(1.0, np.abs(b))
        if not np.all(rel <= 1e-7):
            return {"is_mod2pi": False, "k_set": [], "strata_k": {}, "exact_strata": [], "shifted_strata": []}
        ks = sorted({int(x) for x in n})
        strata_k[s] = ks
        all_k.update(ks)
        if ks == [0]:
            exact_strata.append(s)
        else:
            shifted_strata.append(s)

    return {
        "is_mod2pi": any_eval,
        "k_set": sorted(all_k),
        "strata_k": strata_k,
        "exact_strata": exact_strata,
        "shifted_strata": shifted_strata,
    }


def analyze_mod2pi_commonalities(records: list[dict[str, Any]]) -> dict[str, Any]:
    """Extract structural, algebraic, and topological commonalities across all
    identities found ``mod 2πi`` (i.e. ``exp(lhs) = exp(rhs)``)."""
    from collections import Counter

    if not records:
        return {"count": 0, "clusters": [], "winding_spectrum": {}, "k_site_counts": {}}

    k_site_counts: Counter[str] = Counter()
    unwinding_kind_counts: Counter[str] = Counter()
    novelty_tier_counts: Counter[str] = Counter()
    layer_counts: Counter[str] = Counter()
    k_val_counts: Counter[int] = Counter()
    cluster_map: dict[tuple, list[dict[str, Any]]] = {}

    for r in records:
        dk = r.get("delta_k", "")
        has_kexp = "K_exp(" in dk
        has_klog = "K_log(" in dk
        has_kprod = "K_prod(" in dk
        if has_kexp:
            k_site_counts["K_exp"] += 1
        if has_klog:
            k_site_counts["K_log"] += 1
        if has_kprod:
            k_site_counts["K_prod"] += 1

        ukind = r.get("unwinding_kind", "unknown")
        ntier = r.get("novelty_tier", "unknown")
        unwinding_kind_counts[ukind] += 1
        novelty_tier_counts[ntier] += 1
        layer_counts[f"L{r['layer']}"] += 1

        k_set = tuple(r.get("k_set", []))
        for kv in k_set:
            k_val_counts[kv] += 1

        key = (
            ukind,
            ntier,
            has_kexp,
            has_klog,
            has_kprod,
            bool(r.get("eml_holds")),
        )
        cluster_map.setdefault(key, []).append(r)

    clusters = []
    for (ukind, ntier, hkexp, hklog, hkprod, has_exact_sector), members in sorted(
        cluster_map.items(), key=lambda kv: -len(kv[1])
    ):
        sites = [s for s, on in (("K_exp", hkexp), ("K_log", hklog), ("K_prod", hkprod)) if on]
        clusters.append({
            "count": len(members),
            "unwinding_kind": ukind,
            "novelty_tier": ntier,
            "unwinding_sites": sites,
            "has_exact_equality_sector": has_exact_sector,
            "layers": sorted({f"L{m['layer']}" for m in members}),
            "observed_k_values": sorted({kv for m in members for kv in m.get("k_set", [])}),
            "examples": [
                {
                    "formula": f"{m['lhs_formula']} = {m['rhs_formula']}",
                    "k_set": m.get("k_set", []),
                    "exact_strata": m.get("eml_holds", []),
                    "delta_k": m.get("delta_k", ""),
                }
                for m in members[:5]
            ],
        })

    return {
        "count": len(records),
        "k_site_counts": dict(k_site_counts),
        "unwinding_kind_counts": dict(unwinding_kind_counts),
        "novelty_tier_counts": dict(novelty_tier_counts),
        "layer_counts": dict(sorted(layer_counts.items())),
        "winding_spectrum": {str(k): v for k, v in sorted(k_val_counts.items())},
        "shared_invariant": (
            "Every mod-2πi identity satisfies exp(lhs) = exp(rhs) across all evaluable "
            "complex strata while lhs - rhs = 2πi * ΔK, where ΔK in Z comes from discrete "
            "branch-cut jumps at EML Log sites: K_exp(u) = round(Im(u)/(2π)) from Log(exp u), "
            "K_prod(a*b) in {-1,0,+1} from multiplicative Log splitting, and K_log(w) at cut crossings."
        ),
        "clusters": clusters,
    }


def verify_layer_identities(
    compiled: list[dict[str, Any]],
    *,
    compiled_mod2pi: list[dict[str, Any]] | None = None,
    basis_rules: list[ruler.Rule] | None = None,
    pts: Points | None = None,
    check_ruler: bool = True,
    max_judge_rand_size: int = 180,
    max_ruler_tree_size: int = 250,
    max_exact_eval_size: int = 600,
) -> dict[str, Any]:
    """Run compiled higher-layer EML ASTs through EML Stage 3 + Stage 4:
    ``laws.judge`` -> ``novelty`` -> ``ruler.derivable`` -> ``sectors`` ->
    108-digit Arb ball enclosures, while logging ALL ``mod 2πi`` congruences and
    extracting their structural commonalities.
    """
    pts = pts or Points.default()
    if check_ruler and basis_rules is None:
        basis_rules = DP.load_n6_basis()
    ruler_budget = ruler.Budget(iterations=3, nodes=1_500, seconds=0.4, work=20_000)

    records: list[dict[str, Any]] = []
    mod2pi_records: list[dict[str, Any]] = []
    seen_mod2pi_formulas: set[tuple[str, str]] = set()
    rejected_judge = 0
    filtered_mod2pi = 0
    derived_n6 = 0
    arb_passed = 0

    def _arb_check_pair(lhs: Node, rhs: Node, domains: list[str], exp_mode: bool = False) -> dict[str, Any]:
        c = Circuit()
        if exp_mode:
            il = c.from_tree(EML(lhs, Leaf(0)))
            ir = c.from_tree(EML(rhs, Leaf(0)))
        else:
            il = c.from_tree(lhs)
            ir = c.from_tree(rhs)
        checked = 0
        arb_ok = 0
        max_err = 0.0
        for env_mp in DP._domain_points(domains or ["generic"]):
            try:
                env_c = {1: complex(env_mp["x"]), 2: complex(env_mp["y"])}
                vals, _ = c.evaluate_ball(360, env=env_c)
                bl, br = vals[il], vals[ir]
                diff_b = bl - br
                rel = float(abs(complex(diff_b.real, diff_b.imag))
                            / max(1.0, abs(complex(bl.real, bl.imag)),
                                  abs(complex(br.real, br.imag))))
                max_err = max(max_err, rel)
                checked += 1
                if diff_b.contains(0):
                    arb_ok += 1
            except Exception:
                continue
        return {
            "passed": (checked >= 2) and (max_err < 1e-60) and (arb_ok >= 1),
            "points_checked": checked,
            "arb_zero_enclosures": arb_ok,
            "max_rel_err": max_err,
        }

    def _record_mod2pi(item: dict[str, Any], idn: laws.Identity, m2p: dict[str, Any],
                       nov_cls: dict, unw: dict, status: str) -> None:
        fkey = (item["lhs_str"], item["rhs_str"])
        if fkey in seen_mod2pi_formulas:
            return
        seen_mod2pi_formulas.add(fkey)
        exp_arb = _arb_check_pair(item["lhs_eml"], item["rhs_eml"], ["generic"], exp_mode=True)
        mod2pi_records.append({
            "lhs_formula": item["lhs_str"],
            "rhs_formula": item["rhs_str"],
            "layer": item["layer"],
            "macro_ops": item["macro_ops"],
            "origin": item["origin"],
            "status": status,
            "eml_label": idn.label,
            "eml_holds": list(idn.holds),
            "eml_fails": list(idn.fails),
            "k_set": m2p["k_set"],
            "strata_k": m2p["strata_k"],
            "shifted_strata": m2p["shifted_strata"],
            "novelty_tier": nov_cls["tier"],
            "unwinding_kind": unw["classification"],
            "delta_k": unw["delta_k"],
            "lhs_tree_size": item["lhs_tree_size"],
            "rhs_tree_size": item["rhs_tree_size"],
            "exp_arb_108d": exp_arb,
        })

    for item in compiled:
        lhs, rhs = item["lhs_eml"], item["rhs_eml"]
        max_sz = max(item["lhs_tree_size"], item["rhs_tree_size"])
        use_rand = max_sz <= max_judge_rand_size
        idn = laws.judge(lhs, rhs, points=pts, random_search=use_rand)
        # Fast vectorized random sweep on holding strata when full boundary bisection is skipped
        if idn.alive and not use_rand:
            from eml.lawlib import sample as law_sample, vec_eval
            rng_fast = np.random.default_rng(77)
            for s in list(idn.holds):
                rx = law_sample(s, rng_fast, 512)
                ry = law_sample(s, rng_fast, 512)
                lv_r = vec_eval(lhs, rx, ry)
                rv_r = vec_eval(rhs, rx, ry)
                ev = ~(lv_r[2] | lv_r[3] | rv_r[2] | rv_r[3])
                if ev.any():
                    a_r, b_r = lv_r[0][ev], rv_r[0][ev]
                    rel_r = np.abs(a_r - b_r) / np.maximum(1.0, np.maximum(np.abs(a_r), np.abs(b_r)))
                    if float(np.max(rel_r)) > 1e-6:
                        idn.status[s] = "fails"
                        idn.reason[s] = "fast_random"
        nov_cls = novelty.classify_rule_value(lhs, rhs, idn.label)
        unw = novelty.analyze_mod2pi_cancellation(lhs, rhs)
        m2p = inspect_eml_mod2pi(lhs, rhs, pts)
        is_mod2pi = bool(idn.mod2pi) or bool(m2p["is_mod2pi"])

        if not idn.alive:
            if is_mod2pi:
                _record_mod2pi(item, idn, m2p, nov_cls, unw, "pure_mod2pi_congruence")
            rejected_judge += 1
            continue

        useless_m2p = unw["classification"] == "redundant_global" or (
            nov_cls["tier"] == "useless_global_cancellation" and unw["classification"] != "sector_log_cancellation"
        )
        if is_mod2pi:
            _record_mod2pi(
                item, idn, m2p, nov_cls, unw,
                "filtered_redundant_mod2pi" if useless_m2p else "verified_domain_and_mod2pi",
            )
        if useless_m2p:
            filtered_mod2pi += 1
            continue

        is_der = False
        if check_ruler and basis_rules is not None and max_sz <= max_ruler_tree_size:
            is_der, _ = ruler.derivable(lhs, rhs, idn.holds, basis_rules, ruler_budget, pts)
        if is_der:
            derived_n6 += 1
            continue

        # Stage 4: 108-digit Arb verification via DAG Circuit (linear in DAG size)
        arb_res = _arb_check_pair(lhs, rhs, list(idn.holds), exp_mode=False)
        if max_sz <= max_exact_eval_size and arb_res["passed"]:
            with mp.workdps(105):
                for env_mp in DP._domain_points(list(idn.holds))[:3]:
                    try:
                        vl = exact_eval.evaluate(lhs, env_mp)
                        vr = exact_eval.evaluate(rhs, env_mp)
                        err_mp = float(abs(vl - vr) / max(mp.mpf(1), abs(vl), abs(vr)))
                        arb_res["max_rel_err"] = max(arb_res["max_rel_err"], err_mp)
                    except Exception:
                        pass
            arb_res["passed"] = arb_res["max_rel_err"] < 1e-60

        if arb_res["passed"]:
            arb_passed += 1

        records.append({
            "lhs_formula": item["lhs_str"],
            "rhs_formula": item["rhs_str"],
            "layer": item["layer"],
            "macro_ops": item["macro_ops"],
            "origin": item["origin"],
            "domain_hint": item["domain_hint"],
            "eml_label": idn.label,
            "eml_holds": list(idn.holds),
            "eml_mod2pi": is_mod2pi,
            "mod2pi_k_set": m2p["k_set"] if is_mod2pi else [],
            "novelty_tier": nov_cls["tier"],
            "unwinding_kind": unw["classification"],
            "delta_k": unw["delta_k"],
            "lhs_dag_gates": item["lhs_dag"],
            "rhs_dag_gates": item["rhs_dag"],
            "lhs_tree_size": item["lhs_tree_size"],
            "rhs_tree_size": item["rhs_tree_size"],
            "compression_ratio": round(
                (item["lhs_tree_size"] + item["rhs_tree_size"]) / max(1, item["macro_ops"]), 1
            ),
            "judge_random_search": use_rand,
            "arb_108d": arb_res,
        })

    # Inspect directly discovered exp(lhs) == exp(rhs) mod-2pi*i congruences
    for item in (compiled_mod2pi or []):
        lhs, rhs = item["lhs_eml"], item["rhs_eml"]
        max_sz = max(item["lhs_tree_size"], item["rhs_tree_size"])
        idn = laws.judge(lhs, rhs, points=pts, random_search=(max_sz <= max_judge_rand_size))
        nov_cls = novelty.classify_rule_value(lhs, rhs, idn.label)
        unw = novelty.analyze_mod2pi_cancellation(lhs, rhs)
        m2p = inspect_eml_mod2pi(lhs, rhs, pts)
        if bool(idn.mod2pi) or bool(m2p["is_mod2pi"]):
            _record_mod2pi(item, idn, m2p, nov_cls, unw, "exp_congruence_mod2pi")

    commonalities = analyze_mod2pi_commonalities(mod2pi_records)

    return {
        "compiled_checked": len(compiled),
        "rejected_judge": rejected_judge,
        "filtered_mod2pi": filtered_mod2pi,
        "derived_n6": derived_n6,
        "verified_count": len(records),
        "arb_108d_passed": arb_passed,
        "identities": records,
        "mod2pi_identities": mod2pi_records,
        "mod2pi_commonalities": commonalities,
    }
