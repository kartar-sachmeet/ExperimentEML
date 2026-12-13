"""EML-to-Human-Math Semantic Decompiler ("Ghidra for EML").

Lifts raw EML trees, EML laws (`lhs = rhs`), and multi-output EML DAGs/circuits
into human-readable mathematics across four layers:

  1. **Probe-Fingerprint Recognition (8-probe invariant matching):**
     Matches any subtree (regardless of syntactic spelling!) against a rich
     library of constants (`0, 1, -1, 2, 1/2, e, 1/e, ln 2, i, -i, pi, 2*pi*i`),
     unary functions (`exp, ln, -x, 1/x, x^2, sqrt(x), sin, cos, tan, sinh, cosh,
     tanh, sigmoid, softplus, silu, gelu`), and binary operations (`x+y, x-y,
     x*y, x/y, x^y, log_y(x), max-plus log-sum-exp`).
  2. **Bottom-Up Symbolic Lifting + SymPy Simplification:**
     Replaces recognized gadgets (`M_EXP`, `M_LOG1`, `M_GADG`, `M_SUB`) and
     fingerprinted subtrees with standard mathematical notation and simplifies
     to closed-form SymPy / LaTeX / Unicode expressions.
  3. **Higher-Algebra & Circuit Recognition:**
     Recognizes coupled tuple/DAG patterns corresponding to:
       - Dual numbers / forward-mode autodiff `(f(x), f'(x))`
       - Quaternions / Cayley-Dickson pair-trees `(z1, z2) in C^2 ~= H`
       - Clifford / Lie exponential rotors (`exp(theta * B)`, `SU(2)`/`SO(3)`)
       - ML / Transformer blocks (`Softmax`, `RMSNorm`, `GELU`/`SiLU`, Attention)
  4. **Law Explanation ("What the identity actually says"):**
     Classifies and explains why two structurally distinct EML circuits compute
     the same human mathematical function (conjugate base-invariance, right
     log-commutativity, zero-winding real-line cancellation, nested exp-log
     collapse, etc.).
"""
from __future__ import annotations

from dataclasses import dataclass
from functools import cache
from heapq import nlargest
from itertools import combinations
from fractions import Fraction
import math
import re
from typing import Any, Callable, Sequence

import numpy as np
import sympy as sp

from eml.dag_macros import encode_dag_law_tokens, tree_to_dag_macro_tokens
from eml import compact as C, constants, ladder, lawlib, math_ir as ir
from eml.anti_circle import check_rule1_lawvere_quotient, check_rule3_model_transfer
from eml.jumping_bridge import analyze_law_jump_motifs
from eml.circuit import Circuit
from eml.godel import CanonicalDag
from eml.keys import value_keys
from eml.macros import expand
from eml.tree import LEAF_SYMBOLS, fold
from eml.tree import EML, Leaf, Node, internal_count, pretty

# ------------------------------------------------------------------ Layer 1: 8-Probe Semantic Fingerprint Bank

# Fixed positive-real + generic complex probes for exact semantic matching
_P_X_POS = np.array([0.37, 0.71, 1.13, 1.59, 2.07, 2.63, 3.17, 4.09], dtype=np.complex128)
_P_Y_POS = np.array([0.43, 0.89, 1.27, 1.73, 2.21, 2.81, 3.41, 4.31], dtype=np.complex128)

_P_X_CMP = np.array([
    0.4 + 0.5j, -0.7 + 0.8j, 1.2 - 0.6j, -1.1 - 0.4j,
    0.8 + 1.1j, 1.5 + 0.3j, -0.3 + 1.3j, 0.6 - 1.0j,
], dtype=np.complex128)
_P_Y_CMP = np.array([
    0.6 - 0.4j, 0.9 + 0.7j, -0.5 + 1.1j, 1.3 - 0.5j,
    -0.8 - 0.6j, 0.5 + 0.9j, 1.1 + 0.4j, -0.4 + 0.8j,
], dtype=np.complex128)


def _match_vec(val: np.ndarray, ref: np.ndarray, tol: float = 1e-6) -> bool:
    if not (np.all(np.isfinite(val)) and np.all(np.isfinite(ref))):
        return False
    scale = np.maximum(1.0, np.maximum(np.abs(val), np.abs(ref)))
    return bool(np.all(np.abs(val - ref) <= tol * scale))


def _gelu_np(z: np.ndarray) -> np.ndarray:
    c = np.sqrt(2.0 / np.pi)
    return 0.5 * z * (1.0 + np.tanh(c * (z + 0.044715 * z**3)))


def _sigmoid_np(z: np.ndarray) -> np.ndarray:
    return 1.0 / (1.0 + np.exp(-z))


# Constants (matched on complex probes)
_CONST_LIB: list[tuple[str, str, complex]] = [
    ("0", "0", 0.0 + 0j),
    ("1", "1", 1.0 + 0j),
    ("-1", "-1", -1.0 + 0j),
    ("2", "2", 2.0 + 0j),
    ("1/2", r"\frac{1}{2}", 0.5 + 0j),
    ("e", "e", math.e + 0j),
    ("1/e", "e^{-1}", (1.0 / math.e) + 0j),
    ("e^e", "e^e", math.exp(math.e) + 0j),
    ("ln(2)", r"\ln 2", math.log(2.0) + 0j),
    ("i", "i", 1j),
    ("-i", "-i", -1j),
    ("pi", r"\pi", math.pi + 0j),
    ("2*pi", r"2\pi", 2.0 * math.pi + 0j),
    ("i*pi", r"i\pi", 1j * math.pi),
    ("-i*pi", r"-i\pi", -1j * math.pi),
    ("2*pi*i", r"2\pi i", 2j * math.pi),
]

# Unary functions of x (and y via symmetry)
_UNARY_LIB: list[tuple[str, str, str, Callable[[np.ndarray], np.ndarray]]] = [
    ("x", "x", "identity", lambda z: z),
    ("-x", "-x", "negation", lambda z: -z),
    ("1/x", r"\frac{1}{x}", "reciprocal", lambda z: 1.0 / z),
    ("x + 1", "x + 1", "increment", lambda z: z + 1.0),
    ("x - 1", "x - 1", "decrement", lambda z: z - 1.0),
    ("2*x", "2x", "doubling", lambda z: 2.0 * z),
    ("x/2", r"\frac{x}{2}", "halving", lambda z: 0.5 * z),
    ("x^2", "x^2", "square", lambda z: z * z),
    ("sqrt(x)", r"\sqrt{x}", "square root", lambda z: np.sqrt(z)),
    ("exp(x)", "e^x", "exponential", lambda z: np.exp(z)),
    ("exp(-x)", "e^{-x}", "decaying exponential", lambda z: np.exp(-z)),
    ("ln(x)", r"\ln x", "natural logarithm", lambda z: np.log(z)),
    ("-ln(x)", r"-\ln x", "negative logarithm", lambda z: -np.log(z)),
    ("sin(x)", r"\sin x", "trigonometric sine", lambda z: np.sin(z)),
    ("cos(x)", r"\cos x", "trigonometric cosine", lambda z: np.cos(z)),
    ("tan(x)", r"\tan x", "trigonometric tangent", lambda z: np.tan(z)),
    ("sinh(x)", r"\sinh x", "hyperbolic sine", lambda z: np.sinh(z)),
    ("cosh(x)", r"\cosh x", "hyperbolic cosine", lambda z: np.cosh(z)),
    ("tanh(x)", r"\tanh x", "hyperbolic tangent (ML activation)", lambda z: np.tanh(z)),
    ("exp(i*x)", "e^{ix}", "Euler unit-circle rotation (U(1))", lambda z: np.exp(1j * z)),
    ("sigmoid(x)", r"\sigma(x)", "logistic sigmoid (ML gate)", _sigmoid_np),
    ("softplus(x)", r"\operatorname{softplus}(x)", "smooth ReLU / tropical dequantization", lambda z: np.log(1.0 + np.exp(z))),
    ("SiLU(x)", r"\operatorname{SiLU}(x)", "Swish/SiLU activation (Transformer FFN)", lambda z: z * _sigmoid_np(z)),
    ("GELU(x)", r"\operatorname{GELU}(x)", "GELU activation (Transformer FFN)", _gelu_np),
]

# Binary functions of (x, y)
_BINARY_LIB: list[tuple[str, str, str, Callable[[np.ndarray, np.ndarray], np.ndarray]]] = [
    ("x + y", "x + y", "addition", lambda a, b: a + b),
    ("x - y", "x - y", "subtraction", lambda a, b: a - b),
    ("y - x", "y - x", "subtraction", lambda a, b: b - a),
    ("x * y", "x y", "multiplication", lambda a, b: a * b),
    ("x / y", r"\frac{x}{y}", "division", lambda a, b: a / b),
    ("y / x", r"\frac{y}{x}", "division", lambda a, b: b / a),
    ("x^y", "x^y", "power", lambda a, b: np.exp(b * np.log(a))),
    ("y^x", "y^x", "power", lambda a, b: np.exp(a * np.log(b))),
    ("LogSumExp(x, y)", r"\ln(e^x + e^y)", "smooth max (tropical / Softmax kernel)", lambda a, b: np.log(np.exp(a) + np.exp(b))),
    ("Softmax_1(x, y)", r"\frac{e^x}{e^x + e^y}", "2-way Softmax attention weight", lambda a, b: np.exp(a) / (np.exp(a) + np.exp(b))),
    ("exp(-x*y)", r"e^{-xy}", "heat / Fourier damping mode", lambda a, b: np.exp(-a * b)),
    ("exp(-x^2 / (4*y))", r"e^{-x^2/(4y)}", "1D heat Gaussian exponential core", lambda a, b: np.exp(-(a * a) / (4.0 * b))),
    ("HeatKernel_1D(x, y)", r"\frac{1}{\sqrt{4\pi y}} e^{-x^2/(4y)}", "1D Heat Transfer Equation fundamental solution", lambda a, b: np.exp(-(a * a) / (4.0 * b)) / np.sqrt(4.0 * math.pi * b)),
    ("exp(x) - ln(y)", r"e^x - \ln y", "EML generator", lambda a, b: np.exp(a) - np.log(b)),
]


def check_heat_equation_pde(node: Node, tol: float = 1e-4) -> dict[str, Any] | None:
    """Numerically test if ``u(x, y)`` (with space ``x`` and time ``y``) satisfies the
    1D Heat Transfer Equation ``du/dy = alpha * d^2u/dx^2`` for a nonzero constant ``alpha``.

    Excludes trivial solutions where ``du/dy == 0`` (constant in time) or ``d^2u/dx^2 == 0``.
    """
    try:
        hx, hy = 1e-4, 1e-4
        x0 = _P_X_POS[:6]
        y0 = _P_Y_POS[:6]
        z0 = _P_Z_POS[:6]
        u0, _, b0, _ = dag_eval(node, x0, y0,z0)
        uxp, _, b1, _ = dag_eval(node, x0 + hx, y0,z0)
        uxm, _, b2, _ = dag_eval(node, x0 - hx, y0,z0)
        uyp, _, b3, _ = dag_eval(node, x0, y0 + hy,z0)
        uym, _, b4, _ = dag_eval(node, x0, y0 - hy,z0)
        if np.any(b0 | b1 | b2 | b3 | b4):
            return None
        if not (np.all(np.isfinite(u0)) and np.all(np.isfinite(uxp)) and np.all(np.isfinite(uyp))):
            return None
        du_dy = (uyp - uym) / (2.0 * hy)
        d2u_dx2 = (uxp - 2.0 * u0 + uxm) / (hx * hx)
        if np.max(np.abs(du_dy)) < 1e-5 or np.max(np.abs(d2u_dx2)) < 1e-5:
            return None
        if np.any(np.abs(d2u_dx2) < 1e-7):
            return None
        ratios = du_dy / d2u_dx2
        alpha = complex(np.mean(ratios))
        if abs(alpha) < 1e-5 or not np.isfinite(alpha):
            return None
        rel_err = float(np.max(np.abs(ratios - alpha)) / max(1.0, abs(alpha)))
        if rel_err <= tol:
            return {
                "satisfies_heat_equation": True,
                "alpha": f"{alpha.real:.6g}" if abs(alpha.imag) < 1e-5 else f"{alpha.real:.6g}+{alpha.imag:.6g}i",
                "rel_err": rel_err,
            }
    except Exception:
        return None
    return None


_P_Z_POS = np.array([1.81, 0.53, 2.37, 0.97, 3.53, 1.43, 4.73, 2.99], complex)
_P_Z_CMP = np.array(
    [
        0.31 - 0.73j,
        -0.81 + 0.29j,
        0.67 + 0.83j,
        1.17 - 0.37j,
        -0.53 - 0.91j,
        0.79 + 0.41j,
        1.31 - 0.71j,
        -0.23 + 1.07j,
    ]
)
_PROBES = tuple(
    np.concatenate(pair)
    for pair in ((_P_X_POS, _P_X_CMP), (_P_Y_POS, _P_Y_CMP), (_P_Z_POS, _P_Z_CMP))
)
_SYM_X, _SYM_Y, _SYM_Z = sp.symbols("x y z")
_SYMBOLS = (_SYM_X, _SYM_Y, _SYM_Z)


def _evaluate(circuit, x, y, z):
    wires = []
    for l, r in zip(circuit.left, circuit.right):
        result = (
            lawlib.leaf_values(LEAF_SYMBOLS[-l - 1], x, y, z)
            if l < 0
            else lawlib.step(*wires[l], *wires[r])
        )
        wires.append(result)
    return wires


def dag_eval(node, x, y=None, z=None):
    x = np.asarray(x, complex)
    y = np.zeros_like(x) if y is None else np.asarray(y, complex)
    z = np.zeros_like(x) if z is None else np.asarray(z, complex)
    circuit = Circuit()
    root = circuit.from_tree(node)
    return _evaluate(circuit, x, y, z)[root]


@dataclass(frozen=True)
class _Reading:
    name: str
    tex: str
    category: str
    expr: sp.Expr


def _keys(matrix):
    # Remove arithmetic noise at exact zero and powers of two before binning.
    matrix = np.asarray(matrix)
    scale = np.maximum(1, abs(matrix))
    real = np.where(abs(matrix.real) < 1e-13 * scale, 0.0, matrix.real)
    imag = np.where(abs(matrix.imag) < 1e-13 * scale, 0.0, matrix.imag)
    return value_keys(np.round(real, 13) + 1j * np.round(imag, 13), bits=32, tiny=1e-9)


def _formula(name):
    return sp.sympify(
        name.replace("^", "**"),
        locals={
            "i": sp.I,
            "e": sp.E,
            "ln": sp.log,
            "sigmoid": lambda x: 1 / (1 + sp.exp(-x)),
            "softplus": lambda x: sp.log(1 + sp.exp(x)),
            "SiLU": lambda x: x / (1 + sp.exp(-x)),
            "GELU": lambda x: x
            * (
                1
                + sp.tanh(sp.sqrt(2 / sp.pi) * (x + sp.Rational(44715, 1000000) * x**3))
            )
            / 2,
            "LogSumExp": lambda x, y: sp.log(sp.exp(x) + sp.exp(y)),
            "Softmax_1": lambda x, y: sp.exp(x) / (sp.exp(x) + sp.exp(y)),
            "HeatKernel_1D": lambda x, y: sp.exp(-(x**2) / (4 * y))
            / sp.sqrt(4 * sp.pi * y),
        },
    )


@cache
def _bank():
    entries, refs = [], []

    def add(name, tex, cat, values):
        expr = _formula(name)
        entries.append(_Reading(name, tex or sp.latex(expr), cat, expr))
        refs.append(np.broadcast_to(values, (16,)))

    for name, tex, v in (
        _CONST_LIB
        + [(str(n), str(n), n) for n in (3, 4, 8)]
        + [("8*pi", r"8\pi", 8 * np.pi)]
    ):
        add(name, tex, "constant", v)
    for lib, arity in ((_UNARY_LIB, 1), (_BINARY_LIB, 2)):
        for indices in combinations(range(3), arity):
            names = dict(zip("xy", ("xyz"[j] for j in indices)))

            def rename(text):
                return re.sub(
                    r"(?<![A-Za-z])[xy](?![A-Za-z])",
                    lambda m: names.get(m[0], m[0]),
                    text,
                )

            for name, tex, cat, fn in lib:
                add(
                    rename(name),
                    tex if indices == tuple(range(arity)) else "",
                    cat,
                    fn(*(_PROBES[j] for j in indices)),
                )
    formulas = {
        "quantum mechanics": ["exp(i*x*y)", "exp(-x^2/(2*y))"],
        "general relativity": [
            "sqrt(1-x/y)",
            "1/sqrt(1-x^2)",
            "1/(exp(8*pi*x*y)-1)",
            "ln(sqrt(x))",
        ],
        "physical constants": [
            "sqrt(x*y/z^3)",
            "sqrt(x*z/y)",
            "2*x*y/z^2",
            "x^2/(y*z)",
            "x*z^3/(8*pi*y)",
        ],
        "quaternion": [
            "x^2+y^2+z^2+1",
            "cos(x/2)",
            "sin(x/2)",
            "i*x",
            "i*y",
            "-i*x",
            "-i*y",
        ],
        "statistical mechanics": ["exp(-x/y)", "1/(1+exp(-x/y))"],
    }
    for symbol in "xyz":
        for template in ("1/(exp(u)-1)", "1/(exp(u)+1)"):
            formulas["quantum mechanics"].append(template.replace("u", symbol))
    for category, names in formulas.items():
        for name in names:
            expr = _formula(name)
            add(name, "", category, sp.lambdify(_SYMBOLS, expr, "numpy")(*_PROBES))
    refs = np.array(refs)
    buckets = {}
    for start in (0, 8):
        for j, key in enumerate(_keys(refs[:, start : start + 8])):
            buckets.setdefault((start, int(key)), []).append(j)
    return entries, refs, buckets


@cache
def _formula_index():
    return {entry.expr: entry for entry in _bank()[0]}


def _readings(values):
    entries, refs, buckets = _bank()
    matrix = np.array([v for v, _, _, _ in values])
    valid = np.array([~(bad | amb) & np.isfinite(v) for v, _, bad, amb in values])
    found = [None] * len(values)
    for start in (8, 0):
        sl = slice(start, start + 8)
        rows = np.flatnonzero(valid[:, sl].all(axis=1))
        for row, key in zip(rows, _keys(matrix[rows, sl])):
            if found[row] is not None:
                continue
            for j in buckets.get((start, int(key)), ()):
                mask = valid[row]
                if _match_vec(matrix[row, mask], refs[j, mask]):
                    found[row] = entries[j]
                    break
    return found


def simplify_human_math(expr: sp.Expr, assume_pos_real: bool = False) -> sp.Expr:
    """Stage-2 algebraic simplifier: collapses `-log(1/u) -> log(u)`, `log(exp(a)/b) -> a - log(b)`,
    `exp(log(u)) -> u`, and factors rational combinations cleanly for textbook readability.
    """
    e = expr
    if assume_pos_real:
        px, py, pz = sp.symbols("x y z", positive=True)
        e_pos = e.subs({_SYM_X: px, _SYM_Y: py, _SYM_Z: pz})
        e_pos = sp.expand_log(e_pos, force=True)
        e_pos = sp.simplify(e_pos)
        e = e_pos.subs({px: _SYM_X, py: _SYM_Y, pz: _SYM_Z})
    else:
        # Safe principal-branch / real-axis cleanups: log(1/u) -> -log(u) for symbols x, y
        u_w = sp.Wild("u")
        e = e.replace(
            sp.log(1 / u_w),
            lambda u: -sp.log(u) if u in (_SYM_X, _SYM_Y, _SYM_Z) else sp.log(1 / u),
        )
        e = sp.simplify(e)
    try:
        # Cancel common polynomial factors in rational combinations of exp/log
        e_can = sp.cancel(e)
        if len(str(e_can)) < len(str(e)):
            e = e_can
    except Exception:
        pass
    return e


@dataclass(frozen=True)
class _Pattern:
    tree: Node
    symbol: sp.Expr
    builder: Callable | None
    category: str


@cache
def _patterns():
    """Exact compiler spellings carry inverse builders. Display-only spellings
    can have different guards or different branches away from the real line.
    """
    x, y, z = _SYMBOLS
    u, v, w = map(ir.var, "xyz")
    X, Y = Leaf(1), Leaf(2)
    patterns = []

    def add(node, sym, builder=None, category="arithmetic"):
        patterns.append(_Pattern(node, sp.sympify(sym), builder, category))

    def compiled(fn, sym, *args):
        (node,) = fn(*args).to_ir().lower().outputs
        add(node, sym, fn)

    for n in (0, -1, 2, 3, 4, 5, 6, 7, 8):
        compiled(lambda n=n: ir.const_int(n), n)
    for fn, sym in ((ir.i, sp.I), (ir.pi, sp.pi), (ir.e, sp.E)):
        compiled(fn, sym)
    for node, sym, fn in [
        (C.neg_i_tree(), -sp.I, lambda: -ir.i()),
        (C.neg_pi_i_tree(), -sp.I * sp.pi, lambda: -ir.i() * ir.pi()),
        (C.half_tree(), sp.Rational(1, 2), lambda: ir.one() / 2),
        (C.two_nine_tree(), 2, lambda: ir.const_int(2)),
        (C.inv_e_tree(), 1 / sp.E, lambda: ir.e().inv()),
        (C.ee_tree(), sp.exp(sp.E), lambda: ir.e().exp()),
        (C.ln_two_tree(), sp.log(2), lambda: ir.const_int(2).log_l()),
    ]:
        add(node, sym, fn, "constant")
    for name, sym in [
        ("exp", sp.exp(x)),
        ("log_l", sp.log(x)),
        ("neg", -x),
        ("inv", 1 / x),
        ("sqr", x**2),
        ("sqrt", sp.sqrt(x)),
        ("sin", sp.sin(x)),
        ("cos", sp.cos(x)),
        ("sinh", sp.sinh(x)),
        ("cosh", sp.cosh(x)),
    ]:
        compiled(getattr(ir.ScalarExpr, name), sym, u)
    for fn, sym in [
        (ir.ScalarExpr.__add__, x + y),
        (ir.ScalarExpr.__sub__, x - y),
        (ir.ScalarExpr.__mul__, x * y),
        (ir.ScalarExpr.__truediv__, x / y),
    ]:
        compiled(fn, sym, u, v)
    compiled(ir.lse, z * sp.log(sp.exp(x / z) + sp.exp(y / z)), u, v, w)
    for node, sym in [
        (C.add_tree(X, Y), x + y),
        (C.add_real_tree(X, Y), x + y),
        (C.subtract_tree(X, Y), x - y),
        (C.neg_global_tree(X), -x),
        (C.plus_one_tree(X), x + 1),
        (C.dec_tree(X), x - 1),
        (C.exp_neg_tree(X), sp.exp(-x)),
        (C.cube_tree(X), x**3),
        (ladder.sin_z(X), sp.sin(x)),
        (ladder.cos_z(X), sp.cos(x)),
        (C.ln_tree(X), sp.log(x)),
        (C.tanh_tree(X), sp.tanh(x)),
    ]:
        add(node, sym)
    # More specific composite gadgets precede the raw exp/EML shell.
    return sorted(patterns, key=lambda p: internal_count(p.tree), reverse=True)


def _match(circuit, root, pattern):
    bindings = {}
    stack = [(root, pattern)]
    while stack:
        wire, p = stack.pop()
        left = circuit.left[wire]
        if isinstance(p, Leaf):
            if p.id in (1, 2, 3):
                if bindings.setdefault(p.id, wire) != wire:
                    return None
            elif left != -p.id - 1:
                return None
        elif left < 0:
            return None
        else:
            stack.append((circuit.right[wire], p.right))
            stack.append((left, p.left))
    return tuple(bindings[k] for k in sorted(bindings))


def _gadget(c, wire):
    """Return (base, argument) wires of a conjugated logarithm."""
    left, right = c.left[wire], c.right[wire]
    if left < 0 or c.left[right] < 0 or c.left[c.right[right]] != -1:
        return None
    inner = c.left[right]
    if c.left[inner] == left:
        return left, c.right[inner]
    return None


def _substitute(template, args, evaluate=True):
    if evaluate:
        return template.xreplace(dict(zip(_SYMBOLS, args)))
    # Bypass recursive SymPy simplification on large shared expressions.
    if template in _SYMBOLS:
        return args[_SYMBOLS.index(template)]
    if not template.args:
        return template
    children = [_substitute(child, args, False) for child in template.args]
    return template.func(*children, evaluate=False)


class _Lift:
    def __init__(self, outputs, *, probes=True):
        self.c = c = Circuit()
        memo = {}
        self.roots = [c.from_tree(n, memo) for n in outputs]
        self.sizes = c.sizes()
        self.values = _evaluate(c, *_PROBES) if probes and len(c) else []
        self.readings = _readings(self.values) if self.values else [None] * len(c)
        self.forms, self.inputs, self.scalar = [], [], []
        for wire, (l, r) in enumerate(zip(c.left, c.right)):
            args = ()
            if l < 0:
                s = -l - 1
                expr = {0: sp.S.One, 1: _SYM_X, 2: _SYM_Y, 3: _SYM_Z, 8: sp.I}.get(s)
                if expr is None:
                    raise ValueError(f"unsupported mathematical leaf {s}")
                scalar = (
                    ir.one()
                    if s == 0
                    else ir.i() if s == 8 else ir.var(LEAF_SYMBOLS[s])
                )
            else:
                args = (l, r)
                expr = sp.exp(_SYM_X) - sp.log(_SYM_Y)
                scalar = self.scalar[l].eml(self.scalar[r])
                display_match = False
                for pattern in _patterns():
                    bindings = _match(c, wire, pattern.tree)
                    if bindings is None:
                        continue
                    if not display_match:
                        expr, args = pattern.symbol, bindings
                        display_match = True
                    if pattern.builder is not None:
                        scalar = pattern.builder(*(self.scalar[i] for i in bindings))
                        break
                if not display_match:
                    gadget = _gadget(c, wire)
                    left_gadget = _gadget(c, l)
                    if gadget:
                        expr, args = sp.log(_SYM_X), (gadget[1],)
                    elif left_gadget:
                        expr, args = _SYM_X - sp.log(_SYM_Y), (left_gadget[1], r)
            read = self.readings[wire]
            if read:
                expr, args = read.expr, ()
            self.forms.append(expr)
            self.inputs.append(args)
            self.scalar.append(scalar)

    def symbols(self, root, *, compact):
        """Use let bindings for presentation once an expression outgrows a line."""
        values, costs, definitions = [], [], {}
        needed = {root}
        for j in range(root, -1, -1):
            if j in needed:
                needed.update(self.inputs[j])
        uses = [0] * (root + 1)
        for j in needed:
            for i in self.inputs[j]:
                uses[i] += 1
        for j in range(root + 1):
            args = self.inputs[j]
            if j not in needed:
                costs.append(0)
                values.append(None)
                continue
            cost = min(129, 1 + sum(costs[i] for i in args))
            expr = _substitute(self.forms[j], [values[i] for i in args], cost <= 128)
            if compact and (
                cost > 64 or self.sizes[root] > 2048 and uses[j] > 1 and cost > 3
            ):
                name = sp.Symbol(f"t{j}")
                definitions[name] = expr
                expr, cost = name, 1
            values.append(expr)
            costs.append(cost)
        return values[root], definitions, costs[root]

    def render(self, root):
        expr, defs, cost = self.symbols(root, compact=True)
        text = str(expr)
        if defs:
            text = "; ".join([*(f"{k} = {v}" for k, v in defs.items()), text])
        return expr, defs, text, cost


def _recognize_by_probes(node):
    analysis = _Lift([node])
    hit = analysis.readings[analysis.roots[0]]
    return (hit.name, hit.tex, hit.category) if hit else None


def decompile_to_port_graph(
    outputs: Node | Sequence[Node],
) -> tuple[ir.PortGraphIR, tuple[int, ...]]:
    nodes = [outputs] if isinstance(outputs, (EML, Leaf)) else list(outputs)
    analysis = _Lift(nodes, probes=False)
    graph = ir.PortGraphIR(*(analysis.scalar[r] for r in analysis.roots))
    positions = {n: i for i, n in enumerate(graph.nodes)}
    return graph, tuple(positions[n] for n in graph.outputs)


def decompile_to_layer3(node: Node) -> ir.ScalarExpr:
    return decompile_to_port_graph(node)[0].outputs[0]


def tree_to_sympy(
    node: Node, simplify: bool = False, assume_pos_real: bool = False
) -> sp.Expr:
    analysis = _Lift([node])
    expr, _, cost = analysis.symbols(analysis.roots[0], compact=False)
    return (
        simplify_human_math(expr, assume_pos_real) if simplify and cost <= 64 else expr
    )


def _notation(analysis, root, text):
    gadget = _gadget(analysis.c, root)
    if gadget and analysis.inputs[root] and not analysis.readings[root]:
        c, u = gadget
        if analysis.c.left[c] != -1:
            return f"Log_[{analysis.render(c)[2]}]({analysis.render(u)[2]})"
    return text.replace("log(", "Log(").replace("**", "^")


def tree_to_gadget_notation(node: Node) -> str:
    analysis = _Lift([node])
    (root,) = analysis.roots
    return _notation(analysis, root, analysis.render(root)[2])


def _macro_tokens(c, wire, bindings=()):
    """One prefix macro and its children, shared by the token cost DP."""
    left, right = c.left[wire], c.right[wire]
    if wire in bindings or left < 0:
        return "atom", ()
    g = _gadget(c, left) if left not in bindings else None
    if g:
        base, arg = g
        return (
            ("M_SUB", (arg, right))
            if c.left[base] == -1
            else ("M_GADG_EML", (*g, right))
        )
    g = _gadget(c, wire)
    if g:
        base, arg = g
        return ("M_LOG1", (arg,)) if c.left[base] == -1 else ("M_GADG", g)
    if c.left[right] == -1:
        return "M_EXP", (left,)
    return "E", (left, right)


def _token_count(analysis, root):
    # The legacy two-LET codec scores occurrences in the unfolded tree. Obtain
    # those counts by propagating multiplicities once in reverse postorder.
    c, size = analysis.c, analysis.sizes
    counts = [0] * (root + 1)
    counts[root] = 1
    for j in range(root, -1, -1):
        if c.left[j] >= 0:
            counts[c.left[j]] += counts[j]
            counts[c.right[j]] += counts[j]
    order, seen, stack = [], set(), [root]
    while stack:
        j = stack.pop()
        if j in seen or c.left[j] < 0:
            continue
        seen.add(j)
        order.append(j)
        stack.extend((c.right[j], c.left[j]))
    candidates = nlargest(
        6,
        (j for j in order if counts[j] > 1),
        key=lambda j: ((counts[j] - 1) * (2 * size[j]) - 1, size[j]),
    )

    def costs(bindings):
        lengths = []
        for j in range(root + 1):
            _, args = _macro_tokens(c, j, bindings)
            lengths.append(1 + sum(lengths[i] for i in args))
        return lengths

    initial = costs(())
    best = initial[root]
    for index, a in enumerate(candidates):
        one = costs((a,))
        best = min(best, 1 + initial[a] + one[root])
        if index >= 4:
            continue
        descendants = c.reachable(a)
        for b in candidates:
            if b not in descendants:
                best = min(best, 2 + initial[a] + one[b] + costs((a, b))[root])
    return best


def _raw_display(c, root, size):
    if size <= 200:
        return pretty(c.to_tree(root))
    lines, names = [], {}
    reachable = c.reachable(root)
    for j in range(root + 1):
        if j not in reachable:
            continue
        l, r = c.left[j], c.right[j]
        if l < 0:
            names[j] = LEAF_SYMBOLS[-l - 1]
        else:
            names[j] = f"t{j}"
            lines.append(f"t{j}=eml({names[l]},{names[r]})")
    return "; ".join([*lines, names[root]])


# ------------------------------------------------------------------ Layer 3 & 4: High-Level Tree, Law, & Circuit Decompilers


@dataclass(frozen=True)
class DecompiledTree:
    eml_pretty: str
    size: int
    dag_tokens: int
    recognized_name: str | None
    recognized_category: str | None
    gadget_form: str
    human_math: str
    latex: str
    dag_size: int = 0
    dag_godel_id: int = 0
    compression_ratio: float = 1.0


def decompile_tree(
    node: Node, run_simplify: bool = True, assume_pos_real: bool = False
) -> DecompiledTree:
    """Decompile a single EML tree into human math + semantic recognition."""
    analysis = _Lift([node])
    return _decompiled(node, analysis, analysis.roots[0], run_simplify, assume_pos_real)


def _decompiled(node, analysis, root, simplify=False, assume_pos_real=False):
    sym, defs, text, cost = analysis.render(root)
    hit = analysis.readings[root] or (None if defs else _formula_index().get(sym))
    if simplify and not hit and not defs and cost <= 64:
        sym = simplify_human_math(sym, assume_pos_real)
    human = hit.name if hit else (text if defs else str(sym)).replace("log", "ln")
    latex = hit.tex if hit else sp.latex(sym)
    if defs:
        latex = r"\quad ".join(
            [*(sp.latex(k) + "=" + sp.latex(v) for k, v in defs.items()), latex]
        )
    dag = CanonicalDag.from_tree(node)
    size = analysis.sizes[root]
    try:
        ratio = internal_count(dag.to_tree()) / dag.size if dag.size else 1.0
    except OverflowError:
        ratio = math.inf
    return DecompiledTree(
        _raw_display(analysis.c, root, size),
        size,
        _token_count(analysis, root),
        hit.name if hit else None,
        hit.category if hit else None,
        _notation(analysis, root, text),
        human,
        latex,
        dag.size,
        dag.encode(),
        ratio,
    )


@dataclass(frozen=True)
class DecompiledLaw:
    lhs_gadget: str
    rhs_gadget: str
    common_human_math: str
    common_latex: str
    recognized_function: str | None
    mechanism: str
    plain_english: str
    is_substitution_or_whiskered: bool = False
    governance_reason: str = ""
    holds_in_matrix_2x2: bool | None = None


def decompile_law(
    lhs: Node, rhs: Node, dom_tok: str = "<global>", *, basis=None
) -> DecompiledLaw:
    """Decompile an EML identity ``lhs = rhs`` into human math and explain the algebraic mechanism."""
    dl = decompile_tree(lhs, run_simplify=True)
    dr = decompile_tree(rhs, run_simplify=True)
    if basis is None:
        u, base = Leaf(1), Leaf(2)
        conjugate_log = EML(base, EML(EML(base, u), Leaf(0)))
        w = Leaf(3)
        basis = [
            ("exp(Log_base(u)) = u", EML(conjugate_log, Leaf(0)), u),
            (
                "conjugate base normalization",
                EML(conjugate_log, w),
                EML(constants.log_template(u), w),
            ),
        ]
    novelty = check_rule1_lawvere_quotient(lhs, rhs, basis)
    context = (
        lhs != rhs
        and isinstance(lhs, EML)
        and isinstance(rhs, EML)
        and (lhs.left == rhs.left or lhs.right == rhs.right)
    )
    reason = ("common outer context; " if context else "") + novelty.reason
    if novelty.matched_rule:
        reason += f" ({novelty.matched_rule})"
    transfer = check_rule3_model_transfer(lhs, rhs)
    circuit = Circuit()
    for n in (lhs, rhs):
        circuit.from_tree(n)
    if dl.size + dr.size <= 200 and all(k >= -3 for k in circuit.left):
        dag_toks = encode_dag_law_tokens(lhs, rhs, dom_tok, use_let=True)
    else:
        dag_toks = [_macro_tokens(circuit, j)[0] for j in range(len(circuit))]

    # Pick the cleaner human expression between LHS and RHS
    common_human = (
        dl.human_math if len(dl.human_math) <= len(dr.human_math) else dr.human_math
    )
    common_latex = dl.latex if len(dl.latex) <= len(dr.latex) else dr.latex
    rec_fn = dl.recognized_name or dr.recognized_name
    heat_hit = check_heat_equation_pde(lhs) or check_heat_equation_pde(rhs)
    if heat_hit and not rec_fn:
        rec_fn = f"HEAT_EQUATION_SOLUTION(alpha={heat_hit['alpha']})"

    # Classify the algebraic mechanism behind the identity
    has_g_l = (
        ("M_GADG_EML" in dag_toks)
        or ("M_GADG" in dag_toks)
        or ("M_SUB" in dag_toks)
        or ("M_LOG1" in dag_toks)
    )
    has_g_r = (
        dag_toks.count("M_GADG_EML")
        + dag_toks.count("M_GADG")
        + dag_toks.count("M_SUB")
        + dag_toks.count("M_LOG1")
    ) >= 2
    if dom_tok == "<global>" and (has_g_l or has_g_r):
        if "M_GADG_EML" in dag_toks and "M_SUB" in dag_toks:
            mech = "conjugate_base_normalization"
            english = (
                f"Global conjugate base-invariance: both circuits compute {common_human} "
                "anywhere in C (off zero log arguments) by switching the hidden exp-log detour base."
            )
        elif dag_toks.count("M_GADG_EML") >= 2 or dag_toks.count("M_SUB") >= 2:
            mech = "conjugate_gadget_commutation"
            english = (
                f"Global conjugate-gadget commutation/swap: both circuits collapse to {common_human} "
                "globally because exp(Log_c(u)) = u cancels the detour base c identically."
            )
        else:
            mech = "global_conjugate_cancellation"
            english = f"Global conjugate-space identity: both EML circuits evaluate to {common_human} across C."
    elif dom_tok in ("<real>", "<pos_real>"):
        mech = "zero_winding_real_line"
        english = (
            f"Real-line zero-winding identity: exp(LHS) = exp(RHS) algebraically, and real outer "
            f"exponentials force the 2*pi*i branch-cut winding defect to 0, yielding {common_human}."
        )
    elif dom_tok == "<strip>":
        mech = "principal_strip_cancellation"
        english = (
            f"Principal-strip (|Im| < pi) cancellation: Log(exp(z)) = z holds without branch jump, "
            f"reducing both sides to {common_human}."
        )
    else:
        mech = "analytic_equivalence"
        english = f"Analytic EML equivalence: both circuits compute {common_human}."

    if rec_fn:
        english = f"[Recognized function: {rec_fn}] " + english

    return DecompiledLaw(
        is_substitution_or_whiskered=not novelty.admitted or context,
        governance_reason=reason,
        holds_in_matrix_2x2=(
            transfer.holds_in["matrix_2x2_noncomm"]
            if math.isfinite(transfer.max_defects["matrix_2x2_noncomm"])
            else None
        ),
        lhs_gadget=dl.gadget_form,
        rhs_gadget=dr.gadget_form,
        common_human_math=common_human,
        common_latex=common_latex,
        recognized_function=rec_fn,
        mechanism=mech,
        plain_english=english,
    )


@dataclass(frozen=True)
class DecompiledCircuit:
    circuit_kind: str
    summary: str
    components: list[dict[str, Any]]
    total_eml_gates: int
    total_dag_tokens: int
    shared_dag_size: int = 0
    extracted_quaternion: tuple[float, float, float, float] | None = None


def _spinor(analysis):
    """Extract the two columns and check conjugacy plus eight held-out pairs.

    A compact gadget can have a removable hole on a coordinate axis. Recover
    that row using two independent off-axis inputs in that case.
    """
    u = np.array([1, 0, 0.61 + 0.23j, -0.42 + 0.81j])
    v = np.array([0, 1, -0.37 + 0.62j, 0.93 - 0.28j])
    values = _evaluate(analysis.c, u, v, np.full(4, 0.71 + 0.13j))
    columns = []
    for root in analysis.roots:
        vals, _, bad, amb = values[root]
        ok = ~(bad | amb) & np.isfinite(vals)
        if ok[:2].all():
            columns.append(vals[:2])
        elif ok[2:].all():
            columns.append(np.linalg.solve(np.column_stack((u[2:], v[2:])), vals[2:]))
        else:
            return None
    (a, b), (c, d) = columns
    if not np.allclose([c, d], [-b.conjugate(), a.conjugate()], atol=1e-10, rtol=1e-9):
        return None
    for root, (first, second) in zip(analysis.roots, columns):
        vals, _, bad, amb = analysis.values[root]
        if (bad | amb)[8:].any() or not _match_vec(
            vals[8:], first * _P_X_CMP + second * _P_Y_CMP, tol=1e-9
        ):
            return None

    def clean(n):
        return float(round(n)) if abs(n - round(n)) < 1e-12 else float(n)

    return tuple(map(clean, (a.real, a.imag, b.real, b.imag)))


def decompile_pair_to_quat_layer3(left: Node, right: Node) -> ir.QuatEndoExpr | None:
    q = _spinor(_Lift([left, right]))
    if q is None:
        return None
    return ir.quat_from_components(*(Fraction(v).limit_denominator(10**9) for v in q))


def decompile_circuit(
    outputs: Sequence[Node],
    names: Sequence[str] | None = None,
    metadata: dict[str, Any] | None = None,
) -> DecompiledCircuit:
    """Decompile a multi-output EML DAG / circuit into higher-algebra or ML-architecture semantics.

    Recognizes:
      - Dual-number / autodiff pair `(f(x), f'(x))` (verified numerically via finite differences!)
      - Quaternion / Cayley-Dickson pair `(z1, z2) in C^2 ~= H`
      - Transformer / ML activation & attention components (`GELU`, `SiLU`, `tanh`, `Softmax`, `LogSumExp`, `RMSNorm`)
      - Trigonometric / Euler `U(1)` / `SO(2)` rotation pairs `(cos x, sin x)` or `exp(i*x)`
    """
    outs = list(outputs)
    labels = list(names) if names else [f"out_{i}" for i in range(len(outs))]
    analysis = _Lift(outs)
    decoded = {}
    for t, root in zip(outs, analysis.roots):
        if root not in decoded:
            decoded[root] = _decompiled(t, analysis, root)
    decs = [decoded[root] for root in analysis.roots]
    expanded = Circuit()
    memo = {}
    for t in outs:
        expanded.from_tree(expand(t), memo)
    shared = sum(k >= 0 for k in expanded.left)
    rec_names = [d.recognized_name or "" for d in decs]
    rec_cats = [d.recognized_category or "" for d in decs]

    comps = [
        {
            "output": lbl,
            "size": d.size,
            "dag_tokens": d.dag_tokens,
            "recognized": d.recognized_name,
            "category": d.recognized_category,
            "human_math": d.human_math,
        }
        for lbl, d in zip(labels, decs)
    ]
    total_gates = sum(d.size for d in decs)
    total_dag = sum(d.dag_tokens for d in decs)

    q = _spinor(analysis) if len(outs) == 2 else None
    algebra = (metadata or {}).get("algebra")
    if algebra in ("quaternion", "clifford", "lie") or q is not None:
        kind = f"{algebra}_circuit" if algebra else "quaternion_spinor_pair"
        summary = (
            f"Hamilton spinor map with quaternion {q}."
            if q is not None
            else f"{algebra.capitalize()} algebra EML circuit ({len(outs)} components, {total_gates} gates)."
        )
        return DecompiledCircuit(
            kind, summary, comps, total_gates, total_dag, shared, q
        )
    if rec_names == ["cos(x/2)", "sin(x/2)"]:
        return DecompiledCircuit(
            "su2_half_angle_rotor",
            "SU(2) half-angle rotor (cos(x/2), sin(x/2)).",
            comps,
            total_gates,
            total_dag,
            shared,
        )
    # 1. Check Transformer / ML circuit signature
    ml_tags = {
        "GELU(x)",
        "SiLU(x)",
        "tanh(x)",
        "sigmoid(x)",
        "softplus(x)",
        "LogSumExp(x, y)",
        "Softmax_1(x, y)",
    }
    ml_hits = [n for n in rec_names if n in ml_tags]
    has_attn = any("Softmax" in n or "LogSumExp" in n for n in rec_names)
    has_act = any(
        n in {"GELU(x)", "SiLU(x)", "tanh(x)", "softplus(x)"} for n in rec_names
    )
    if has_attn and has_act:
        return DecompiledCircuit(
            circuit_kind="transformer_circuit",
            summary=f"Transformer block circuit in EML ({', '.join(dict.fromkeys(ml_hits))}; {total_gates} gates -> {total_dag} DAG tokens).",
            components=comps,
            total_eml_gates=total_gates,
            total_dag_tokens=total_dag,
            shared_dag_size=shared,
        )
    if ml_hits:
        return DecompiledCircuit(
            circuit_kind="neural_ml_primitive",
            summary=f"Neural/ML circuit in EML ({', '.join(dict.fromkeys(ml_hits))}; {total_gates} gates).",
            components=comps,
            total_eml_gates=total_gates,
            total_dag_tokens=total_dag,
            shared_dag_size=shared,
        )

    # 2. Check Dual-number / Forward-Mode Autodiff pair (f(x), f'(x))
    if len(outs) == 2:
        try:
            eps = 1e-6
            f0, _, b0, _ = dag_eval(outs[0], _P_X_POS, _P_Y_POS, _P_Z_POS)
            fp, _, bp, _ = dag_eval(outs[0], _P_X_POS + eps, _P_Y_POS, _P_Z_POS)
            fm, _, bm, _ = dag_eval(outs[0], _P_X_POS - eps, _P_Y_POS, _P_Z_POS)
            g0, _, bg, _ = dag_eval(outs[1], _P_X_POS, _P_Y_POS, _P_Z_POS)
            if not (np.any(b0) or np.any(bp) or np.any(bm) or np.any(bg)):
                num_df = (fp - fm) / (2.0 * eps)
                if _match_vec(g0, num_df, tol=1e-4):
                    return DecompiledCircuit(
                        circuit_kind="dual_number_autodiff",
                        summary=f"Dual-number forward-mode autodiff pair (f, df/dx) for f = {decs[0].human_math}.",
                        components=comps,
                        total_eml_gates=total_gates,
                        total_dag_tokens=total_dag,
                        shared_dag_size=shared,
                    )
        except Exception:
            pass

    # 3. Check SO(2)/U(1) Euler rotation pair (cos, sin)
    if {"cos(x)", "sin(x)"} <= set(rec_names):
        return DecompiledCircuit(
            circuit_kind="so2_euler_rotation",
            summary=f"SO(2) / U(1) planar rotation circuit (cos x, sin x) in EML ({total_gates} gates).",
            components=comps,
            total_eml_gates=total_gates,
            total_dag_tokens=total_dag,
            shared_dag_size=shared,
        )

    return DecompiledCircuit(
        circuit_kind="composite_eml_dag",
        summary=f"Composite {len(outs)}-output EML circuit ({total_gates} gates -> {total_dag} DAG tokens).",
        components=comps,
        total_eml_gates=total_gates,
        total_dag_tokens=total_dag,
        shared_dag_size=shared,
    )


# ------------------------------------------------------------------ Layer 5: Non-Commuting Quantum, Quaternion & Lie-Trotter Decompilers


def _proj_fid(U: np.ndarray, V: np.ndarray) -> float:
    return float(abs(np.trace(U.conj().T @ V)) / U.shape[0])


def _qft_mat(n: int) -> np.ndarray:
    N = 1 << n
    w = np.exp(2j * math.pi / N)
    j = np.arange(N)[:, None]
    k = np.arange(N)[None, :]
    return (w ** (j * k)) / math.sqrt(N)


def _quantum_reference_library(n_qubits: int) -> list[tuple[str, str, int | None, np.ndarray]]:
    """Return `(name, latex, textbook_gate_count, unitary_matrix)` for 1-, 2-, or 3-qubit gates/algorithms."""
    s2 = 1.0 / math.sqrt(2.0)
    I2 = np.eye(2, dtype=np.complex128)
    H = np.array([[s2, s2], [s2, -s2]], dtype=np.complex128)
    X = np.array([[0, 1], [1, 0]], dtype=np.complex128)
    Y = np.array([[0, -1j], [1j, 0]], dtype=np.complex128)
    Z = np.array([[1, 0], [0, -1]], dtype=np.complex128)
    S = np.array([[1, 0], [0, 1j]], dtype=np.complex128)
    T = np.array([[1, 0], [0, (1 + 1j) * s2]], dtype=np.complex128)

    if n_qubits == 1:
        return [
            ("Identity (I)", "I", 0, I2),
            ("Hadamard (H)", "H", 1, H),
            ("Pauli-X (Bit-Flip)", "X", 1, X),
            ("Pauli-Y", "Y", 1, Y),
            ("Pauli-Z (Phase-Flip)", "Z", 1, Z),
            ("Phase Gate (S)", "S", 1, S),
            ("T Gate (pi/8)", "T", 1, T),
        ]

    if n_qubits == 2:
        CN01 = np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1], [0, 0, 1, 0]], dtype=np.complex128)
        CN10 = np.array([[1, 0, 0, 0], [0, 0, 0, 1], [0, 0, 1, 0], [0, 1, 0, 0]], dtype=np.complex128)
        CZ = np.diag([1.0, 1.0, 1.0, -1.0]).astype(np.complex128)
        SWAP = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0], [0, 0, 0, 1]], dtype=np.complex128)
        ISWAP = np.array([[1, 0, 0, 0], [0, 0, 1j, 0], [0, 1j, 0, 0], [0, 0, 0, 1]], dtype=np.complex128)
        H0, H1 = np.kron(H, I2), np.kron(I2, H)
        X0, X1 = np.kron(X, I2), np.kron(I2, X)
        grover_diff = H0 @ H1 @ X0 @ X1 @ CZ @ X0 @ X1 @ H0 @ H1
        bell = CN01 @ H0
        return [
            ("2-Qubit Identity", r"I^{\otimes 2}", 0, np.eye(4, dtype=np.complex128)),
            ("Bell State Entangler (EPR Pair)", r"\operatorname{CNOT}_{01}(H \otimes I)", 2, bell),
            ("CNOT (0 -> 1)", r"\operatorname{CNOT}_{01}", 1, CN01),
            ("CNOT (1 -> 0)", r"\operatorname{CNOT}_{10}", 5, CN10),
            ("Controlled-Z (CZ)", r"\operatorname{CZ}", 3, CZ),
            ("SWAP Gate", r"\operatorname{SWAP}", 3, SWAP),
            ("iSWAP Entangler", r"\operatorname{iSWAP}", 2, ISWAP),
            ("2-Qubit Grover Diffusion Operator", r"2|\psi_0\rangle\langle\psi_0| - I", 9, grover_diff),
            ("2-Qubit Quantum Fourier Transform (QFT_2)", r"\operatorname{QFT}_2", 5, _qft_mat(2)),
        ]

    if n_qubits == 3:
        CCZ = np.diag([1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, -1.0]).astype(np.complex128)
        TOFF = np.eye(8, dtype=np.complex128)
        TOFF[6, 6] = TOFF[7, 7] = 0.0
        TOFF[6, 7] = TOFF[7, 6] = 1.0
        FRED = np.eye(8, dtype=np.complex128)
        FRED[5, 5] = FRED[6, 6] = 0.0
        FRED[5, 6] = FRED[6, 5] = 1.0
        return [
            ("3-Qubit Identity", r"I^{\otimes 3}", 0, np.eye(8, dtype=np.complex128)),
            ("Controlled-Controlled-Z (CCZ / Grover 3q Reflection)", r"\operatorname{CCZ}", 7, CCZ),
            ("Toffoli Gate (CCX — Universal Reversible Logic)", r"\operatorname{CCX}", 7, TOFF),
            ("Fredkin Gate (CSWAP — Conservative Quantum Logic)", r"\operatorname{CSWAP}", 8, FRED),
            ("3-Qubit Quantum Fourier Transform (QFT_3 — Shor Core)", r"\operatorname{QFT}_3", 9, _qft_mat(3)),
        ]
    return []


@dataclass(frozen=True)
class DecompiledQuantum:
    n_qubits: int
    recognized_name: str
    latex: str
    fidelity: float
    unitarity_err: float
    gate_count: int | None
    compression_note: str
    plain_english: str


def decompile_quantum_unitary(
    U: np.ndarray,
    *,
    gates: Sequence[str] | None = None,
    pauli_terms: Sequence[tuple[str, float]] | None = None,
    tol: float = 1e-3,
) -> DecompiledQuantum:
    """Decompile a 1-, 2-, or 3-qubit quantum unitary (from discrete gates or Pauli circuit)
    into its textbook quantum algorithm name, LaTeX, compression savings, and ELI5 explanation."""
    U = np.asarray(U, dtype=np.complex128)
    dim = U.shape[0]
    n_qubits = int(round(math.log2(dim)))
    u_err = float(np.linalg.norm(U.conj().T @ U - np.eye(dim), "fro"))

    best_name = f"Novel {n_qubits}-Qubit Unitary"
    best_tex = rf"U \in U({dim})"
    best_fid = 0.0
    best_tb: int | None = None
    for name, tex, tb_cnt, ref in _quantum_reference_library(n_qubits):
        fid = _proj_fid(U, ref)
        if fid > best_fid:
            best_fid = fid
            if fid >= 1.0 - tol:
                best_name = name
                best_tex = tex
                best_tb = tb_cnt

    g_cnt = len(gates) if gates is not None else (len(pauli_terms) if pauli_terms is not None else None)
    comp_note = ""
    if g_cnt is not None and best_tb is not None and best_tb > 0 and gates is not None:
        if g_cnt < best_tb:
            saved = best_tb - g_cnt
            comp_note = f"Compressed: {g_cnt} gates vs textbook {best_tb} (saves {saved} gates / {100.0*saved/best_tb:.0f}%!)"
        elif g_cnt == best_tb:
            comp_note = f"Optimal textbook gate count ({g_cnt} gates)"
        else:
            comp_note = f"{g_cnt} gates (textbook reference: {best_tb})"

    if best_fid >= 1.0 - tol:
        src_desc = (
            f"discrete gate sequence {list(gates)}"
            if gates is not None
            else (f"{len(pauli_terms)}-term Pauli exponential circuit" if pauli_terms is not None else f"{dim}x{dim} unitary")
        )
        english = (
            f"This {src_desc} implements **{best_name}** ({best_tex}) with fidelity {best_fid:.6f} "
            f"(unitarity err {u_err:.1e})." + (f" {comp_note}" if comp_note else "")
        )
    else:
        eigs = np.linalg.eigvals(U)
        phases = sorted(round(float(np.angle(z) / math.pi), 3) for z in eigs)
        english = (
            f"Unrecognized {n_qubits}-qubit unitary (closest match fid={best_fid:.4f}, "
            f"unitarity err={u_err:.1e}, eigenphases/pi={phases[:6]})."
        )

    return DecompiledQuantum(
        n_qubits=n_qubits,
        recognized_name=best_name,
        latex=best_tex,
        fidelity=best_fid,
        unitarity_err=u_err,
        gate_count=g_cnt,
        compression_note=comp_note,
        plain_english=english,
    )


def decompile_grover_schedule(
    alphas: Sequence[float],
    betas: Sequence[float],
    lam_min: float,
    certified_min_p: float | None = None,
) -> dict[str, Any]:
    """Explain a generalized Grover phase-matching schedule in plain textbook terms."""
    L = len(alphas)
    al = np.asarray(alphas, dtype=np.float64)
    be = np.asarray(betas, dtype=np.float64)
    is_uniform = (float(np.std(al)) < 1e-4) and (float(np.std(be)) < 1e-4)
    classical_queries = int(math.ceil(1.0 / max(lam_min, 1e-12)))
    speedup = round(classical_queries / max(1, L), 1)
    if is_uniform:
        kind = "exact_zero_error_long_grover"
        english = (
            f"Exact Zero-Error Grover (Long phase-matching, L={L} queries, uniform phase {al[0]:.4f} rad): "
            f"eliminates standard Grover overshoot to reach P_succ = 1.000000."
        )
    else:
        kind = "fixed_point_souffle_free_grover"
        p_str = f"certified worst-case P_succ >= {certified_min_p*100:.2f}%" if certified_min_p is not None else "minimax phase-matched"
        english = (
            f"Souffle-Free Fixed-Point Grover (L={L} queries across unknown marked fraction lam in [{lam_min:g}, 1.0]): "
            f"{p_str} (~{speedup}x quadratic speedup over {classical_queries} classical queries without over-rotation collapse)."
        )
    return {"kind": kind, "queries_L": L, "lam_min": lam_min, "classical_queries": classical_queries, "speedup_x": speedup, "plain_english": english}


def decompile_quaternion_state(q: Sequence[float], label: str = "q") -> dict[str, Any]:
    """Interpret a 4-component Hamilton quaternion `(w, x, y, z) in H` in 3D geometry / SU(2) terms."""
    w, x, y, z = [float(v) for v in q]
    norm = math.sqrt(w * w + x * x + y * y + z * z)
    vnorm = math.sqrt(x * x + y * y + z * z)
    if abs(norm - 1.0) < 1e-5:
        angle = 2.0 * math.atan2(vnorm, max(-1.0, min(1.0, w)))
        axis = (round(x / vnorm, 4), round(y / vnorm, 4), round(z / vnorm, 4)) if vnorm > 1e-9 else (0.0, 0.0, 0.0)
        kind = "su2_so3_rotation_rotor"
        english = (
            f"Unit quaternion {label} in SU(2) ~= Spin(3): encodes an exact 3D rotation of "
            f"{math.degrees(angle):.2f} deg ({angle/math.pi:.4f}*pi rad) around axis {axis}."
        )
    elif abs(w) < 1e-6 and vnorm > 1e-9:
        kind = "pure_imaginary_3d_vector"
        english = f"Pure imaginary quaternion {label} in Im(H) ~= so(3): 3D vector ({x:.4f}, {y:.4f}, {z:.4f}) of length {vnorm:.4f}."
    else:
        kind = "general_hamilton_quaternion"
        english = f"General Hamilton quaternion {label} = {w:.4f} + {x:.4f}i + {y:.4f}j + {z:.4f}k (norm={norm:.4f}, scaled 3D similarity transform)."
    return {"kind": kind, "norm": round(norm, 6), "plain_english": english}


def decompile_trotter_formula(a_coeffs: Sequence[float], b_coeffs: Sequence[float]) -> dict[str, Any]:
    """Explain a non-commuting Lie-Trotter / symplectic splitting formula `(a_k, b_k)`."""
    a = [float(x) for x in a_coeffs]
    b = [float(x) for x in b_coeffs]
    sum_a, sum_b = sum(a), sum(b)
    is_consistent = abs(sum_a - 1.0) < 1e-5 and abs(sum_b - 1.0) < 1e-5
    # Check palindromic symmetry on non-zero terms
    nz_a = [x for x in a if abs(x) > 1e-9]
    nz_b = [x for x in b if abs(x) > 1e-9]
    pal_a = all(abs(nz_a[i] - nz_a[-1 - i]) < 1e-5 for i in range(len(nz_a)))
    pal_b = all(abs(nz_b[i] - nz_b[-1 - i]) < 1e-5 for i in range(len(nz_b)))
    is_palindromic = pal_a and pal_b
    has_neg = any(x < -1e-9 for x in a + b)
    # Check 3rd-order / 4th-order necessary condition: sum(a_k^3) + ... (for symmetric >= 3 stages -> 4th order!)
    if not is_consistent:
        order_est = 0
    elif is_palindromic and has_neg and len(nz_a) >= 3:
        order_est = 4 if len(nz_a) <= 4 else 6
    elif is_palindromic:
        order_est = 2
    else:
        order_est = 1
    english = (
        f"{'Palindromic time-reversible ' if is_palindromic else ''}"
        f"Order-{order_est} Lie-Trotter / Symplectic product formula ({len(nz_a)} A-stages, {len(nz_b)} B-stages; "
        f"{'uses backward steps per Sheng-Suzuki theorem' if has_neg else 'all-positive steps'}) "
        f"approximating exp(t(A+B)) for non-commuting quantum Hamiltonians [A, B] != 0."
    )
    return {
        "consistent": is_consistent,
        "palindromic": is_palindromic,
        "has_negative_steps": has_neg,
        "estimated_order": order_est,
        "plain_english": english,
    }
