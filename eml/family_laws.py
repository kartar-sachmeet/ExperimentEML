"""Family laws: closed forms for sums and products of small expressions.

A family law is ``for all n >= 0: sum_{k=1}^{n} f(k) = F(n)`` (or the same
with a product and ``F(0) = 1``).  Laws are searched at the calculator level
of the ladder (+, -, *, /, exp, log over the index and small integers),
then every side is an EML family via ``eml.family`` (certified gadgets).

Search: bottom-up enumeration of expressions over one index variable,
deduplicated by their values at 0..``N_SIG``-1 (float), so each value class
keeps its smallest expression.  Bodies ``f(k)`` and closed forms ``F(n)``
come from the same enumeration; a sum (product) matches a closed form when
their value vectors agree.  Matches are re-verified at 50 digits for
``n <= N_VERIFY`` and proved in Lean by induction (``lean_source``).

Grades, as in the rest of Exp 8: a match is *probe-true* (equal for
``n <= N_VERIFY``); a law is *proved* only with a kernel-checked theorem.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import mpmath as mp
import numpy as np

N_SIG = 15                   # n = 0..14 for signatures
N_VERIFY = 60
LEAVES = (("v",), ("c", 1), ("c", 2))
UNARY = ("exp", "log")
BINARY = ("add", "sub", "mul", "div")


def _f(op, a, b=None):
    with np.errstate(all="ignore"):
        if op == "exp":
            return np.where(np.abs(a) < 50, np.exp(np.where(np.abs(a) < 50, a, 0)), np.nan)
        if op == "log":
            return np.where(a > 0, np.log(np.where(a > 0, a, 1)), np.nan)
        if op == "add":
            return a + b
        if op == "sub":
            return a - b
        if op == "mul":
            return a * b
        if op == "div":
            return np.where(b != 0, a / np.where(b != 0, b, 1), np.nan)


def _key(v: np.ndarray):
    out = []
    for x in v:
        if not np.isfinite(x) or abs(x) > 1e12:
            out.append(None)
        else:
            out.append(float(f"{x:.11g}") + 0.0)
    return tuple(out)


def enumerate_exprs(max_ops: int, start: int = 0):
    """Value-deduplicated expressions in one index variable ``("v",)``.

    Values are taken at v = start .. start + N_SIG - 1.  Returns
    ``[(expr, ops, values)]`` in order of size."""
    v = np.arange(start, start + N_SIG, dtype=float)
    seen: dict = {}
    by_size: list = [[] for _ in range(max_ops + 1)]
    for leaf in LEAVES:
        val = v.copy() if leaf == ("v",) else np.full(N_SIG, float(leaf[1]))
        k = _key(val)
        if k not in seen:
            seen[k] = leaf
            by_size[0].append((leaf, val))
    for s in range(1, max_ops + 1):
        for op in UNARY:
            for e, val in by_size[s - 1]:
                nv = _f(op, val)
                k = _key(nv)
                if k in seen or all(x is None for x in k):
                    continue
                seen[k] = (op, e)
                by_size[s].append(((op, e), nv))
        for op in BINARY:
            for sa in range(s):
                sb = s - 1 - sa
                for ea, va in by_size[sa]:
                    for eb, vb in by_size[sb]:
                        if op in ("add", "mul") and (sa, repr(ea)) > (sb, repr(eb)):
                            continue
                        nv = _f(op, va, vb)
                        k = _key(nv)
                        if k in seen or all(x is None for x in k):
                            continue
                        seen[k] = (op, ea, eb)
                        by_size[s].append(((op, ea, eb), nv))
    return [(e, s, val) for s, lst in enumerate(by_size) for e, val in lst]


def subst(e, name: str):
    """Rename the index variable ``("v",)`` to ``(name,)``, keeping ``("x",)``."""
    if e == ("v",):
        return (name,)
    if e[0] in ("c", "x"):
        return e
    return (e[0], *[subst(x, name) for x in e[1:]])


def size(e) -> int:
    return 0 if e[0] in ("v", "c", "n", "k", "x") else 1 + sum(size(x) for x in e[1:])


@dataclass
class Law:
    kind: str            # "sum" or "prod"
    body: tuple          # in ("k",)
    closed: tuple        # in ("n",)
    verified_to: int = 0
    lean: str = ""


def search(max_body: int = 3, max_closed: int = 4) -> list[Law]:
    """Sum and product laws ``sum/prod_{k=1}^{n} f(k) = F(n)``, smallest
    closed form per body value class."""
    bodies = enumerate_exprs(max_body, start=1)            # f(1..N_SIG)
    closed = enumerate_exprs(max_closed, start=0)          # F(0..N_SIG-1)
    table: dict = {}
    for e, s, val in closed:
        table.setdefault(_key(val), (e, s))
    laws = []
    for e, s, val in bodies:
        if not np.all(np.isfinite(val)):
            continue
        for kind, acc in (("sum", np.concatenate([[0.0], np.cumsum(val[:-1])])),
                          ("prod", np.concatenate([[1.0], np.cumprod(val[:-1])]))):
            hit = table.get(_key(acc))
            if hit is None:
                continue
            F, fs = hit
            body = subst(e, "k")
            if body[0] in ("k", "c"):
                pass
            laws.append(Law(kind, body, subst(F, "n")))
    return laws


def mp_value(e, env):
    h = e[0]
    if h in ("n", "k", "x"):
        return env[h]
    if h == "c":
        return mp.mpf(e[1])
    a = [mp_value(x, env) for x in e[1:]]
    return {"exp": lambda: mp.exp(a[0]), "log": lambda: mp.log(a[0]),
            "add": lambda: a[0] + a[1], "sub": lambda: a[0] - a[1],
            "mul": lambda: a[0] * a[1], "div": lambda: a[0] / a[1],
            "pow": lambda: a[0] ** a[1]}[h]()


def verify(law: Law, upto: int = N_VERIFY, x_vals: tuple = ()) -> bool:
    xs = [mp.mpf(v) for v in x_vals] if x_vals else [None]
    with mp.workdps(50):
        for xv in xs:
            acc = mp.mpf(0) if law.kind == "sum" else mp.mpf(1)
            for n in range(0, upto + 1):
                env_n = {"n": mp.mpf(n)} if xv is None else {"n": mp.mpf(n), "x": xv}
                try:
                    F = mp_value(law.closed, env_n)
                except (ZeroDivisionError, ValueError):
                    return False
                if abs(acc - F) > mp.mpf("1e-35") * (1 + abs(F)):
                    return False
                env_k = {"k": mp.mpf(n + 1)} if xv is None else {"k": mp.mpf(n + 1), "x": xv}
                try:
                    f = mp_value(law.body, env_k)
                except (ZeroDivisionError, ValueError):
                    return False
                acc = acc + f if law.kind == "sum" else acc * f
    law.verified_to = upto
    return True


def _fx(op, a, b=None):
    with np.errstate(all="ignore"):
        if op == "pow":
            ok = (a > 0) & (np.abs(b) < 20) & (np.abs(b * np.log(np.where(a > 0, a, 1))) < 50)
            return np.where(ok, np.power(np.where(a > 0, a, 1), np.where(ok, b, 0)), np.nan)
        return _f(op, a, b)


def enumerate_exprs_x(max_ops: int, start: int = 0, x_probes: tuple[float, ...] = (0.73, 1.37, 2.11),
                      cap: int = 4000):
    """Value-deduplicated expressions in ``("v",)`` and free ``("x",)``."""
    v = np.arange(start, start + N_SIG, dtype=float)[:, None]
    x = np.asarray(x_probes, dtype=float)[None, :]
    leaves = (("v",), ("x",), ("c", 1), ("c", 2))
    seen: dict = {}
    by_size: list = [[] for _ in range(max_ops + 1)]

    def key2d(arr):
        return _key(arr.ravel())

    for leaf in leaves:
        if leaf == ("v",):
            val = np.broadcast_to(v, (N_SIG, len(x_probes))).copy()
        elif leaf == ("x",):
            val = np.broadcast_to(x, (N_SIG, len(x_probes))).copy()
        else:
            val = np.full((N_SIG, len(x_probes)), float(leaf[1]))
        k = key2d(val)
        if k not in seen:
            seen[k] = leaf
            by_size[0].append((leaf, val))
    for s in range(1, max_ops + 1):
        for op in UNARY:
            for e, val in by_size[s - 1]:
                nv = _fx(op, val)
                k = key2d(nv)
                if k in seen or all(y is None for y in k):
                    continue
                seen[k] = (op, e)
                by_size[s].append(((op, e), nv))
                if len(seen) >= cap:
                    return [(e, sz, val) for sz, lst in enumerate(by_size) for e, val in lst]
        for op in BINARY + ("pow",):
            for sa in range(s):
                sb = s - 1 - sa
                for ea, va in by_size[sa]:
                    for eb, vb in by_size[sb]:
                        if op in ("add", "mul") and (sa, repr(ea)) > (sb, repr(eb)):
                            continue
                        nv = _fx(op, va, vb)
                        k = key2d(nv)
                        if k in seen or all(y is None for y in k):
                            continue
                        seen[k] = (op, ea, eb)
                        by_size[s].append(((op, ea, eb), nv))
                        if len(seen) >= cap:
                            return [(e, sz, val) for sz, lst in enumerate(by_size) for e, val in lst]
    return [(e, sz, val) for sz, lst in enumerate(by_size) for e, val in lst]


def _has_x(e) -> bool:
    if e == ("x",):
        return True
    if e[0] in ("v", "c", "n", "k"):
        return False
    return any(_has_x(a) for a in e[1:])


def search_with_x(max_body: int = 3, max_closed: int = 4,
                  x_probes: tuple[float, ...] = (0.73, 1.37, 2.11),
                  cap: int = 4000) -> list[Law]:
    """Sum and product laws ``sum/prod_{k=1}^{n} f(k, x) = F(n, x)`` with free ``x``."""
    bodies = enumerate_exprs_x(max_body, start=1, x_probes=x_probes, cap=cap)
    closed = enumerate_exprs_x(max_closed, start=0, x_probes=x_probes, cap=cap)
    table: dict = {}
    for e, s, val in closed:
        table.setdefault(_key(val.ravel()), (e, s))
    laws = []
    for e, s, val in bodies:
        if not np.all(np.isfinite(val)) or not _has_x(e):
            continue
        zeros = np.zeros((1, len(x_probes)))
        ones = np.ones((1, len(x_probes)))
        for kind, acc in (("sum", np.vstack([zeros, np.cumsum(val[:-1], axis=0)])),
                          ("prod", np.vstack([ones, np.cumprod(val[:-1], axis=0)]))):
            hit = table.get(_key(acc.ravel()))
            if hit is None:
                continue
            F, _ = hit
            laws.append(Law(kind, subst(e, "k"), subst(F, "n")))
    return laws


# ------------------------------------------------------------------ Lean

def lean_expr(e, var_cast: dict) -> str:
    h = e[0]
    if h in ("n", "k"):
        return var_cast[h]
    if h == "c":
        return f"({e[1]} : ℝ)"
    a = [lean_expr(x, var_cast) for x in e[1:]]
    return {"exp": lambda: f"Real.exp {_p(a[0])}", "log": lambda: f"Real.log {_p(a[0])}",
            "add": lambda: f"({a[0]} + {a[1]})", "sub": lambda: f"({a[0]} - {a[1]})",
            "mul": lambda: f"({a[0]} * {a[1]})", "div": lambda: f"({a[0]} / {a[1]})"}[h]()


def _p(s: str) -> str:
    return s if s.startswith("(") else f"({s})"


PROOF = """  induction n with
  | zero => simp
  | succ m ih =>
    rw [Finset.{op}_range_succ, ih]
    push_cast
    first
    | ring1
    | (field_simp; ring1)
    | (rw [← Real.exp_add]; congr 1; ring1)
    | (rw [← Real.exp_add]; congr 1; field_simp; ring1)
    | (rw [← Real.log_mul (by positivity) (by positivity)]; congr 1; field_simp; ring1)
    | (rw [← Real.log_mul (by positivity) (by positivity)]; congr 1; ring1)
    | (rw [← Real.log_div (by positivity) (by positivity)]; congr 1; field_simp; ring1)
    | (rw [Real.log_mul (by positivity) (by positivity)]; ring1)
    | (simp only [Real.exp_add, Real.exp_sub, Real.exp_log]; field_simp; ring1)
    | (simp [Real.exp_add, Real.exp_log, Real.log_mul, Real.log_div, Real.log_exp]; field_simp; ring1)
"""


def lean_source(name: str, law: Law) -> str:
    body = lean_expr(law.body, {"k": "((k : ℝ) + 1)"})
    closed = lean_expr(law.closed, {"n": "(n : ℝ)"})
    op = "sum" if law.kind == "sum" else "prod"
    sym = "∑" if op == "sum" else "∏"
    return (f"theorem {name} (n : ℕ) :\n    {sym} k ∈ Finset.range n, {body} = {closed} := by\n"
            + PROOF.format(op=op))


def pretty(e) -> str:
    h = e[0]
    if h in ("n", "k", "x"):
        return h
    if h == "c":
        return str(e[1])
    a = [pretty(x) for x in e[1:]]
    return {"exp": lambda: f"exp({a[0]})", "log": lambda: f"log({a[0]})",
            "add": lambda: f"({a[0]} + {a[1]})", "sub": lambda: f"({a[0]} - {a[1]})",
            "mul": lambda: f"{a[0]}*{a[1]}", "div": lambda: f"{a[0]}/{a[1]}",
            "pow": lambda: f"({a[0]})^({a[1]})"}[h]()
