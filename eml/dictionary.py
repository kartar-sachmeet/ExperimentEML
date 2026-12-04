"""A math dictionary (Fungrim) compiled to EML circuits, smallest first.

Each Fungrim ``Equal`` entry gives two (or more) expressions for one
quantity.  Every expression is compiled to an EML tree with the certified
gadgets of ``eml.compact`` and the operator ladder (``eml.ladder``), and its
**circuit size** is the DAG size: identical subtrees are wired once, which is
what a circuit of ``eml`` gates computes with.

Most operations have several certified gadgets with different sizes and
domains (``VARIANTS``): addition is 9 nodes on the reals except ``y = e``,
13 on a strip, 23 on all reals, 37 on the complex plane off a thin set; the
logarithm is 3 nodes off the negative axis or 23 on the whole principal
branch; ``sin`` is the ladder tree or Euler's formula over the generic
gadgets.  For each expression the search enumerates the variant choices,
orders them by circuit size, and keeps the first that evaluates correctly
(branch-exact, 30 digits) at sample points drawn from the entry's own
assumptions.  The smallest circuit for the entry is the smallest valid one
over its sides: the dictionary identity is what licenses choosing the side.

These are upper bounds from a gadget library, not proven minima.
"""
from __future__ import annotations

import itertools
import random
from math import comb, factorial

import mpmath as mp

from eml import compact as C, crossref as X, ladder as LD, vocab
from eml.constants import log_template
from eml.exact_eval import Ambiguous, EvalReject, evaluate_branches
from eml.tree import EML, Leaf, Node

VARIANTS = {
    "add": ("real", "strip", "total", "global"),
    "sub": ("strip", "total", "global"),
    "neg": ("strip", "global"),
    "log": ("template", "full"),
    "sqrt": ("half", "full"),
    "trig": ("ladder", "euler"),
    "atan": ("ladder", "euler"),
    "pow": ("mul", "exp"),
}
MAX_INT = 10 ** 6      # integer literals above this are not compiled
MAX_TERMS = 12         # finite sums/products expanded up to this many terms
MAX_VALIDATE = 8       # variant choices tried per expression
MAX_EVAL_SIZE = 60_000  # formula size above which validation is skipped
POINTS = 8
TOL = mp.mpf("1e-18")
NOT_HOLOMORPHIC = {"Re", "Im", "Conjugate", "Arg", "Sign"}
LIMIT_HEADS = {"Gamma", "Factorial", "Sum", "Product", "Integral", "Limit", "RisingFactorial",
               "Binomial", "Fibonacci", "HarmonicNumber"}


class Unsupported(Exception):
    pass


# ------------------------------------------------------------------ evaluation

def value(e, env):
    """mpmath value (principal branches) of a Fungrim expression."""
    h = e[0]
    if h in ("Parentheses", "Brackets"):
        return value(e[1], env)
    if h == "sym" and e[1] == "GoldenRatio":
        return (1 + mp.sqrt(5)) / 2
    if h in ("Sum", "Product"):
        k, lo, hi = _bounds(e[2])
        vals = [value(e[1], {**env, k: mp.mpf(j)}) for j in range(lo, hi + 1)]
        return mp.fsum(vals) if h == "Sum" else mp.fprod(vals)
    a = lambda i: value(e[i], env)                         # noqa: E731
    extra = {
        "Asin": lambda: mp.asin(a(1)), "Acos": lambda: mp.acos(a(1)), "Asinh": lambda: mp.asinh(a(1)),
        "Cot": lambda: mp.cot(a(1)), "Sec": lambda: mp.sec(a(1)), "Csc": lambda: mp.csc(a(1)),
        "Tanh": lambda: mp.tanh(a(1)), "Sinc": lambda: mp.sinc(a(1)),
        "Gamma": lambda: mp.gamma(a(1)), "Factorial": lambda: mp.factorial(a(1)),
        "Binomial": lambda: mp.binomial(a(1), a(2)),
    }.get(h)
    if extra:
        return extra()
    try:
        return X.ev(e, env)
    except X.Unsupported as u:
        raise Unsupported(str(u))


def _bounds(f):
    if f[0] != "For" or len(f) != 4:
        raise Unsupported("Sum/Product without finite For bounds")
    k = f[1][1]
    try:
        lo, hi = int(value(f[2], {})), int(value(f[3], {}))
    except Exception:
        raise Unsupported("Sum/Product with symbolic or infinite bounds")
    if hi - lo + 1 > MAX_TERMS:
        raise Unsupported("Sum/Product with too many terms")
    return k, lo, hi


def _subst(e, name, val):
    if e == ("sym", name):
        return ("num", val)
    if isinstance(e, tuple) and e and e[0] not in ("num", "sym", "str"):
        return (e[0], *[_subst(x, name, val) for x in e[1:]])
    return e


def _const_int(e):
    """Integer value of a variable-free expression, if it is one."""
    try:
        v = value(e, {})
    except Exception:
        return None
    if mp.im(v) == 0 and mp.re(v) == int(mp.re(v)):
        return int(mp.re(v))
    return None


# ------------------------------------------------------------------ compilation

def ops_used(e, acc=None):
    """Variant classes an expression needs."""
    acc = set() if acc is None else acc
    if not isinstance(e, tuple) or not e or e[0] in ("num", "sym", "str"):
        return acc
    h = e[0]
    cls = {"Add": "add", "Sub": "sub", "Neg": "neg", "Log": "log", "Sqrt": "sqrt", "Pow": "pow",
           "Atan": "atan"}.get(h)
    if cls:
        acc.add(cls)
    if h in ("Sin", "Cos", "Tan", "Cot", "Sec", "Csc", "Sinh", "Cosh", "Tanh"):
        acc.add("trig")
    if h == "Pow":
        acc.add("log")
    for x in e[1:]:
        ops_used(x, acc)
    return acc


def _binary(k: int) -> Node:
    """``k >= 1`` by doubling and adding one (Horner on the binary digits):
    O(log k) gates with ``2`` and ``-1`` shared, instead of ``5k - 1``."""
    t = Leaf(0)
    for bit in bin(k)[3:]:
        t = C.mul_tree(C.two_nine_tree(), t)
        if bit == "1":
            t = C.plus_one_tree(t)
    return t


def _int(k: int) -> Node:
    """Smallest of the unary (``natTree``) and binary integer circuits."""
    if abs(k) > MAX_INT:
        raise Unsupported("integer literal too large")
    if k == 2:
        return C.two_nine_tree()
    if abs(k) < 8:
        return X._int_tree(k)
    pos = _binary(abs(k)) if k > 0 else C.mul_tree(C.neg_one_tree(), _binary(-k))
    unary = X._int_tree(k)
    return min((pos, unary), key=lambda t: sizes(t)[1])


class Compiler:
    def __init__(self, ids: dict, policy: dict):
        self.ids, self.p = ids, policy

    def __call__(self, e) -> Node:
        h, a = e[0], e[1:]
        t, p = self, self.p
        if h in ("Parentheses", "Brackets"):
            return t(a[0])
        if h == "num":
            if isinstance(a[0], int) or float(a[0]).is_integer():
                return _int(int(a[0]))
            raise Unsupported("non-integer literal")
        if h == "sym":
            if a[0] in self.ids:
                return Leaf(self.ids[a[0]])
            if a[0] == "GoldenRatio":
                return t(("Div", ("Add", ("num", 1), ("Sqrt", ("num", 5))), ("num", 2)))
            c = {"Pi": C.pi_compact_tree, "ConstE": C.e_tree, "ConstI": C.i_compact_tree}.get(a[0])
            if c is None:
                raise Unsupported(a[0])
            return c()
        if h in NOT_HOLOMORPHIC:
            raise Unsupported(h)
        k = _const_int(e) if h not in ("Neg",) else None
        if k is not None and abs(k) <= MAX_INT and h in ("Factorial", "Gamma", "Binomial", "Mul",
                                                          "Add", "Sub", "Pow"):
            return _int(k)
        if h == "Neg":
            k = _const_int(e)
            if k is not None and abs(k) <= MAX_INT:
                return _int(k)
            return C.neg_tree(t(a[0])) if p["neg"] == "strip" else C.neg_global_tree(t(a[0]))
        if h == "Add":
            out = t(a[0])
            for b in a[1:]:
                out = self._add(out, t(b))
            return out
        if h == "Sub":
            v = p["sub"]
            if v == "strip":
                return C.subtract_tree(t(a[0]), t(a[1]))
            if v == "total":
                return LD.sub_total(t(a[0]), t(a[1]))
            return C.add_global_tree(t(a[0]), C.neg_global_tree(t(a[1])))
        if h == "Mul":
            out = t(a[0])
            for b in a[1:]:
                out = C.mul_tree(out, t(b))
            return out
        if h == "Div":
            if a[0] == ("num", 1):
                return C.reciprocal_tree(t(a[1]))
            return C.div_tree(t(a[0]), t(a[1]))
        if h == "Exp":
            return EML(t(a[0]), Leaf(0))
        if h == "Log":
            if len(a) != 1:
                raise Unsupported("Log with base")
            return self._log(t(a[0]))
        if h == "Sqrt":
            return self._sqrt(t(a[0]))
        if h == "Pow":
            if a[0] == ("sym", "ConstE"):
                return EML(t(a[1]), Leaf(0))
            n = _const_int(a[1])
            if n is not None and p["pow"] == "mul" and 2 <= n <= 8:
                base = t(a[0])
                out = base
                for _ in range(n - 1):
                    out = C.mul_tree(out, base)
                return out
            if n == -1:
                return C.reciprocal_tree(t(a[0]))
            if a[1] in (("Div", ("num", 1), ("num", 2)),):
                return self._sqrt(t(a[0]))
            return EML(C.mul_tree(t(a[1]), self._log(t(a[0]))), Leaf(0))
        if h in ("Sin", "Cos", "Tan", "Cot", "Sec", "Csc", "Sinh", "Cosh", "Tanh"):
            if p["trig"] == "ladder" or h in ("Sinh", "Cosh", "Tanh"):
                f = {"Sin": LD.sin_z, "Cos": LD.cos_z, "Tan": LD.tan_z, "Cot": LD.cot_z,
                     "Sec": LD.sec_z, "Csc": LD.csc_z, "Sinh": C.sinh_tree, "Cosh": C.cosh_tree,
                     "Tanh": C.tanh_tree}[h]
                return f(t(a[0]))
            z = a[0]
            iz = ("Mul", ("sym", "ConstI"), z)
            sin = ("Div", ("Sub", ("Exp", iz), ("Exp", ("Neg", iz))), ("Mul", ("num", 2), ("sym", "ConstI")))
            cos = ("Div", ("Add", ("Exp", iz), ("Exp", ("Neg", iz))), ("num", 2))
            ex = {"Sin": sin, "Cos": cos, "Tan": ("Div", sin, cos), "Cot": ("Div", cos, sin),
                  "Sec": ("Div", ("num", 1), cos), "Csc": ("Div", ("num", 1), sin)}[h]
            return t(ex)
        if h == "Atan":
            if p["atan"] == "ladder":
                return LD.arctan(t(a[0]))
            iz = ("Mul", ("sym", "ConstI"), a[0])
            return t(("Mul", ("Div", ("sym", "ConstI"), ("num", 2)),
                      ("Sub", ("Log", ("Sub", ("num", 1), iz)), ("Log", ("Add", ("num", 1), iz)))))
        if h == "Asin":
            return LD.arcsin(t(a[0]))
        if h == "Acos":
            return LD.arccos(t(a[0]))
        if h == "Asinh":
            return LD.arsinh(t(a[0]))
        if h == "Abs":
            return LD.abs_tree(t(a[0]))
        if h == "Floor":
            return LD.floor(t(a[0]))
        if h == "Ceil":
            zero = _int(0)
            return LD.sub_total(zero, LD.floor(LD.sub_total(zero, t(a[0]))))
        if h == "Sinc":
            return C.div_tree(LD.sin_z(t(a[0])), t(a[0]))
        if h in ("Sum", "Product"):
            k, lo, hi = _bounds(a[1])
            terms = [_subst(a[0], k, j) for j in range(lo, hi + 1)]
            return t(("Add" if h == "Sum" else "Mul", *terms)) if len(terms) > 1 else t(terms[0])
        raise Unsupported(h)

    def _add(self, a: Node, b: Node) -> Node:
        v = self.p["add"]
        if v == "real":
            return C.add_real_tree(a, b)
        if v == "strip":
            return C.add_tree(a, b)
        if v == "total":
            return LD.add_total(a, b)
        return C.add_global_tree(a, b)

    def _log(self, a: Node) -> Node:
        return log_template(a) if self.p["log"] == "template" else C.ln_tree(a)

    def _sqrt(self, a: Node) -> Node:
        return LD.sqrt_pos(a) if self.p["sqrt"] == "half" else C.sqrt_tree(a)


def policies(classes):
    keys = sorted(classes)
    base = {k: v[-1] for k, v in VARIANTS.items()}
    for combo in itertools.product(*(VARIANTS[k] for k in keys)):
        yield {**base, **dict(zip(keys, combo))}


# ------------------------------------------------------------------ sizes and checks

def sizes(t: Node) -> tuple[int, int]:
    term = vocab.from_tree(t)
    return vocab.size(term), vocab.dag_size(term)


def sample_points(entry, n=POINTS, seed=0):
    """Admissible points (dicts) under the entry's assumptions."""
    vars_ = entry.get("variables", [])
    asm = entry.get("assumptions", ())
    rng = random.Random(f"{entry.get('id')}-{seed}")
    doms = {v: X._domain_of(v, asm) for v in vars_}
    pts, tries = [], 0
    with mp.workdps(30):
        while len(pts) < n and tries < n * 30:
            tries += 1
            try:
                env = {v: X._sample(doms[v], rng, edge=tries % 3 == 0) for v in vars_}
                if asm and not all(X.holds(c, env) for c in asm):
                    continue
            except (X.Unsupported, ZeroDivisionError, ValueError, OverflowError):
                continue
            pts.append(env)
    return pts


def check(tree: Node, expr, names: dict, points) -> dict:
    """Compare the circuit with the expression at every sample point where
    the expression is finite: ``ok`` (equal on every branch the evaluator
    keeps), ``undefined`` (a gadget's excluded point: some log argument is 0),
    ``wrong`` (a different value: a gadget used outside its domain), or
    ``unverifiable`` (too many unresolved cut sites for the float tracker)."""
    out = {"ok": 0, "undefined": 0, "wrong": 0, "unverifiable": 0}
    with mp.workdps(30):
        for env in points:
            try:
                want = value(expr, env)
            except Exception:
                continue
            if mp.isinf(want) or mp.isnan(want):
                continue
            try:
                got = evaluate_branches(tree, {names[v]: env[v] for v in env})
            except Ambiguous:
                out["unverifiable"] += 1
                continue
            except (EvalReject, ZeroDivisionError, ValueError, OverflowError):
                out["undefined"] += 1
                continue
            if any(abs(g - want) > TOL * (1 + abs(want)) for g in got):
                out["wrong"] += 1
                return out
            out["ok"] += 1
    return out


def grade(c: dict) -> str | None:
    if c["wrong"]:
        return None
    total = c["ok"] + c["undefined"] + c["unverifiable"]
    if c["ok"] == total:
        return "exact"
    if c["ok"] and 2 * c["ok"] >= total:
        return "off isolated points"
    return None


def smallest(expr, entry, points) -> dict:
    """Smallest valid circuit for one expression over the variant choices:
    the cheapest that is exact at every sample point, else the cheapest that
    is never wrong and fails only where a gadget is undefined."""
    vars_ = entry.get("variables", [])
    if len(vars_) > 3:
        raise Unsupported("more than 3 variables")
    ids = {v: k + 1 for k, v in enumerate(vars_)}
    names = {v: "xyz"[k] for k, v in enumerate(vars_)}
    cands = {}
    for pol in policies(ops_used(expr)):
        tree = Compiler(ids, pol)(expr)
        size, dag = sizes(tree)
        if (dag, size) not in cands:
            cands[(dag, size)] = (tree, pol)
    tried, fallback = 0, None
    for (dag, size), (tree, pol) in sorted(cands.items(), key=lambda kv: kv[0]):
        if tried >= MAX_VALIDATE:
            break
        if size > MAX_EVAL_SIZE:
            if fallback is None:
                return {"dag": dag, "tree": size, "policy": pol, "grade": "too large to evaluate",
                        "variants": len(cands)}
            break
        tried += 1
        c = check(tree, expr, names, points)
        g = grade(c)
        rec = {"dag": dag, "tree": size, "policy": pol, "classes": sorted(ops_used(expr)),
               "grade": g, "points": c,
               "variants_tried": tried, "variants": len(cands), "_tree": tree}
        if g == "exact" or (g and not points):
            return rec
        if g and fallback is None:
            fallback = rec
    if fallback:
        return fallback
    return {"dag": None, "grade": "no variant valid on the sampled domain",
            "variants_tried": tried, "variants": len(cands)}


def limit_needed(e) -> set:
    """Heads in an expression that need a limit (no finite circuit)."""
    out = set()
    if isinstance(e, tuple) and e and e[0] not in ("num", "sym", "str"):
        if e[0] in LIMIT_HEADS and _const_int(e) is None:
            if e[0] in ("Sum", "Product"):
                try:
                    _bounds(e[2])
                except Unsupported:
                    out.add(e[0])
            else:
                out.add(e[0])
        for x in e[1:]:
            out |= limit_needed(x)
    return out
