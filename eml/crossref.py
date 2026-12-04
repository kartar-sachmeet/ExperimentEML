"""Cross-reference with Fungrim (Johansson's Mathematical Functions Grimoire).

Fungrim's formula files are Python source (``pygrim/formulas/*.py``) that
build entries with ``make_entry(ID(..), Formula(..), Variables(..),
Assumptions(..))``.  They are downloaded code, so they are **parsed with**
``ast`` **and never executed**: each call becomes a nested tuple
``(head, *args)``; names are ``("sym", name)``; numbers ``("num", v)``.

For every ``Equal`` entry built from elementary heads this module:

1. **audits** it numerically at 30 digits under its own assumptions: random
   admissible points plus *edge* points (just above/below the negative real
   axis, on the imaginary axis, at ``Im = +-pi``, near 0 and +-1);
2. **translates** both sides to EML trees with certified gadgets
   (``eml.compact``) and reports formula and DAG sizes;
3. reports where the EML translation, as an identity, holds (strata via
   ``eml.laws.judge``) when it is small enough to judge.

``screen`` classifies our own rules: a rule whose two sides have the same
normal form under ``exp(Log u) = u`` and ``Log(exp u) = u (mod 2 pi i)``
(``eml.vocab.formula``) follows from those two textbook facts, and its only
content is its exact domain.  The others are flagged for a closer look.
"""
from __future__ import annotations

import ast
import random
from pathlib import Path

import mpmath as mp

from eml import compact
from eml.tree import EML, Leaf, Node, internal_count

DPS = 30
ELEMENTARY = ("exp", "log", "sine", "sqrt", "powers", "atan", "pi", "imaginary_unit")


# ------------------------------------------------------------------ parsing

def _conv(node, env):
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
        return (node.func.id, *[_conv(a, env) for a in node.args])
    if isinstance(node, ast.Name):
        return env.get(node.id, ("sym", node.id))
    if isinstance(node, ast.Constant):
        return ("num", node.value) if isinstance(node.value, (int, float)) else ("str", node.value)
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
        return ("Neg", _conv(node.operand, env))
    if isinstance(node, ast.BinOp):
        op = {ast.Add: "Add", ast.Sub: "Sub", ast.Mult: "Mul", ast.Div: "Div",
              ast.Pow: "Pow"}.get(type(node.op))
        if op:
            return (op, _conv(node.left, env), _conv(node.right, env))
    return ("unknown", type(node).__name__)


def parse_file(path: Path) -> list[dict]:
    """Entries of one formula file (static parse, nothing executed)."""
    tree = ast.parse(Path(path).read_text())
    env: dict = {}
    out = []
    for st in tree.body:
        if isinstance(st, ast.Assign) and len(st.targets) == 1 and isinstance(st.targets[0], ast.Name):
            env[st.targets[0].id] = _conv(st.value, env)
        if isinstance(st, ast.Expr) and isinstance(st.value, ast.Call) \
                and getattr(st.value.func, "id", "") == "make_entry":
            parts = [_conv(a, env) for a in st.value.args]
            e = {"topic": Path(path).stem}
            for p in parts:
                if p[0] == "ID":
                    e["id"] = p[1][1]
                elif p[0] == "Formula":
                    e["formula"] = p[1]
                elif p[0] == "Variables":
                    e["variables"] = [v[1] for v in p[1:] if v[0] == "sym"]
                elif p[0] == "Assumptions":
                    e["assumptions"] = p[1:]
            if "formula" in e:
                out.append(e)
    return out


def load(root: Path, topics=ELEMENTARY) -> list[dict]:
    out = []
    for t in topics:
        f = Path(root) / "pygrim" / "formulas" / f"{t}.py"
        if f.exists():
            out += parse_file(f)
    return out


# ------------------------------------------------------------------ evaluation

class Unsupported(Exception):
    pass


def _num(v):
    return mp.mpf(v) if isinstance(v, float) else mp.mpf(int(v))


def ev(e, env):
    """mpmath value of an expression (principal branches, as Fungrim)."""
    h = e[0]
    if h == "num":
        return _num(e[1])
    if h == "sym":
        n = e[1]
        if n in env:
            return env[n]
        c = {"Pi": mp.pi, "ConstE": mp.e, "ConstI": mp.mpc(0, 1)}.get(n)
        if c is None:
            raise Unsupported(n)
        return c
    a = [ev(x, env) for x in e[1:]] if h not in ("Equal",) else None
    f = {
        "Exp": lambda: mp.exp(a[0]), "Log": lambda: _log(a[0]),
        "Sqrt": lambda: mp.sqrt(a[0]), "Pow": lambda: _pow(a[0], a[1]),
        "Add": lambda: sum(a[1:], a[0]), "Sub": lambda: a[0] - a[1],
        "Mul": lambda: _prod(a), "Div": lambda: a[0] / a[1], "Neg": lambda: -a[0],
        "Sin": lambda: mp.sin(a[0]), "Cos": lambda: mp.cos(a[0]), "Tan": lambda: mp.tan(a[0]),
        "Atan": lambda: mp.atan(a[0]), "Sinh": lambda: mp.sinh(a[0]), "Cosh": lambda: mp.cosh(a[0]),
        "Re": lambda: mp.re(a[0]), "Im": lambda: mp.im(a[0]), "Abs": lambda: abs(a[0]),
        "Arg": lambda: mp.arg(a[0]), "Conjugate": lambda: mp.conj(a[0]),
        "Floor": lambda: mp.floor(a[0]), "Ceil": lambda: mp.ceil(a[0]),
    }.get(h)
    if f is None:
        raise Unsupported(h)
    return f()


def _log(z):
    if z == 0:
        raise ZeroDivisionError
    return mp.log(z)


def _pow(a, b):
    if a == 0:
        return mp.mpf(0) if mp.re(b) > 0 else mp.mpf(1) if b == 0 else mp.inf
    return mp.power(a, b)


def _prod(a):
    p = mp.mpf(1)
    for v in a:
        p *= v
    return p


# ------------------------------------------------------------------ assumptions

def member(v, S) -> bool:
    h = S[0]
    if h == "sym":
        n = S[1]
        if n == "CC":
            return True
        if n == "RR":
            return mp.im(v) == 0
        if n in ("ZZ", "QQ"):
            return mp.im(v) == 0 and (n == "QQ" or mp.re(v) == int(mp.re(v)))
        raise Unsupported(n)
    if h == "ZZGreaterEqual":
        return mp.im(v) == 0 and mp.re(v) == int(mp.re(v)) and mp.re(v) >= ev(S[1], {})
    if h == "ZZLessEqual":
        return mp.im(v) == 0 and mp.re(v) == int(mp.re(v)) and mp.re(v) <= ev(S[1], {})
    if h in ("OpenInterval", "ClosedInterval", "OpenClosedInterval", "ClosedOpenInterval"):
        if mp.im(v) != 0:
            return False
        x = mp.re(v)
        lo, hi = (_end(S[1]), _end(S[2]))
        lo_ok = x > lo if h in ("OpenInterval", "OpenClosedInterval") else x >= lo
        hi_ok = x < hi if h in ("OpenInterval", "ClosedOpenInterval") else x <= hi
        return lo_ok and hi_ok
    if h == "Set":
        return any(v == ev(x, {}) for x in S[1:])
    if h == "SetMinus":
        return member(v, S[1]) and not member(v, S[2])
    if h == "Union":
        return any(member(v, s) for s in S[1:])
    raise Unsupported(h)


def _end(e):
    if e == ("sym", "Infinity"):
        return mp.inf
    if e == ("Neg", ("sym", "Infinity")):
        return -mp.inf
    return ev(e, {})


def holds(c, env) -> bool:
    h = c[0]
    if h == "And":
        return all(holds(x, env) for x in c[1:])
    if h == "Or":
        return any(holds(x, env) for x in c[1:])
    if h == "Not":
        return not holds(c[1], env)
    if h == "Element":
        return member(ev(c[1], env), c[2])
    if h == "NotElement":
        return not member(ev(c[1], env), c[2])
    if h in ("Equal", "NotEqual", "Less", "LessEqual", "Greater", "GreaterEqual"):
        vals = [ev(x, env) for x in c[1:]]           # chained: a < b < c
        if h == "Equal":
            return all(v == vals[0] for v in vals[1:])
        if h == "NotEqual":
            return all(vals[i] != vals[j] for i in range(len(vals)) for j in range(i + 1, len(vals)))
        r = [mp.re(v) for v in vals]
        op = {"Less": lambda a, b: a < b, "LessEqual": lambda a, b: a <= b,
              "Greater": lambda a, b: a > b, "GreaterEqual": lambda a, b: a >= b}[h]
        return all(op(r[i], r[i + 1]) for i in range(len(r) - 1))
    raise Unsupported(h)


def _domain_of(var, assumptions):
    """The set a variable is declared in (first ``Element(var, S)``)."""
    stack = list(assumptions)
    while stack:
        c = stack.pop(0)
        if c[0] == "And":
            stack += list(c[1:])
        elif c[0] == "Element" and c[1] == ("sym", var):
            return c[2]
    return ("sym", "CC")


def _edge_points(rng):
    t = rng.uniform(0.05, 4)
    eps = 10 ** -rng.randint(6, 14)
    s = rng.choice([-1, 1])
    return rng.choice([
        mp.mpc(-t, s * eps), mp.mpc(-t, 0), mp.mpc(s * eps, t), mp.mpc(0, s * t),
        mp.mpc(rng.uniform(-3, 3), s * (mp.pi - eps)), mp.mpc(rng.uniform(-3, 3), s * (mp.pi + eps)),
        mp.mpc(s * eps, s * eps), mp.mpc(1 + s * eps, 0), mp.mpc(-1, s * eps),
        mp.mpc(0, s * (1 + eps)), mp.mpc(t, 0)])


def _sample(S, rng, edge):
    h = S[0]
    if h == "sym" and S[1] == "CC":
        return _edge_points(rng) if edge else mp.mpc(rng.uniform(-4, 4), rng.uniform(-4, 4))
    if h == "sym" and S[1] in ("RR", "QQ"):
        if edge:
            return mp.mpf(rng.choice([-1, 1]) * 10 ** -rng.randint(1, 12) + rng.choice([0, 1, -1]))
        return mp.mpf(rng.uniform(-6, 6))
    if h == "sym" and S[1] == "ZZ":
        return mp.mpf(rng.randint(-6, 6))
    if h == "ZZGreaterEqual":
        return mp.mpf(int(ev(S[1], {})) + rng.randint(0, 6))
    if h == "ZZLessEqual":
        return mp.mpf(int(ev(S[1], {})) - rng.randint(0, 6))
    if h in ("OpenInterval", "ClosedInterval", "OpenClosedInterval", "ClosedOpenInterval"):
        lo, hi = _end(S[1]), _end(S[2])
        lo = max(lo, mp.mpf(-8)) if lo != -mp.inf else mp.mpf(-8)
        hi = min(hi, mp.mpf(8)) if hi != mp.inf else mp.mpf(8)
        if edge:
            eps = mp.mpf(10) ** -rng.randint(4, 12)
            return rng.choice([lo + eps, hi - eps])
        return lo + (hi - lo) * rng.random()
    if h == "SetMinus":
        return _sample(S[1], rng, edge)
    if h == "Union":
        return _sample(rng.choice(S[1:]), rng, edge)
    if h == "Set":
        return ev(rng.choice(S[1:]), {})
    raise Unsupported(h)


def audit(entry: dict, n: int = 400, seed: int = 0) -> dict:
    """Numerical check of an ``Equal`` entry under its assumptions."""
    f = entry["formula"]
    if f[0] != "Equal":
        return {"status": "not an equality"}
    rng = random.Random(f"{entry.get('id')}-{seed}")
    vars_ = entry.get("variables", [])
    asm = entry.get("assumptions", ())
    tested = 0
    with mp.workdps(DPS):
        try:
            doms = {v: _domain_of(v, asm) for v in vars_}
            for k in range(n * 6):
                if tested >= n:
                    break
                env = {v: _sample(doms[v], rng, edge=k % 2 == 1) for v in vars_}
                try:
                    if asm and not all(holds(c, env) for c in asm):
                        continue
                    vals = [ev(side, env) for side in f[1:]]
                except (ZeroDivisionError, ValueError, OverflowError):
                    continue
                if any(mp.isinf(v) or mp.isnan(v) for v in vals):
                    continue
                tested += 1
                if _differ(vals, DPS) and _recheck(f, env):
                    return {"status": "counterexample", "tested": tested,
                            "point": {k_: str(x) for k_, x in env.items()},
                            "values": [str(x) for x in vals]}
        except Unsupported as u:
            return {"status": "unsupported", "construct": str(u)}
    if not vars_:
        return {"status": "holds" if tested else "unevaluable", "tested": tested}
    return {"status": "holds" if tested else "no admissible points", "tested": tested}


def _differ(vals, dps) -> bool:
    return any(abs(v - vals[0]) > mp.mpf(10) ** (8 - dps) * (1 + abs(vals[0])) for v in vals[1:])


def _recheck(f, env, dps: int = 80) -> bool:
    """A 30-digit mismatch counts only if it survives at 80 digits (the
    sample point itself is kept exactly as drawn)."""
    with mp.workdps(dps):
        try:
            vals = [ev(side, env) for side in f[1:]]
        except (ZeroDivisionError, ValueError, OverflowError):
            return False
        return _differ(vals, dps // 2)


# ------------------------------------------------------------------ EML translation

_I, _PI = compact.i_compact_tree, compact.pi_compact_tree


def _int_tree(k: int) -> Node:
    if k == 0:
        return EML(Leaf(0), EML(EML(Leaf(0), Leaf(0)), Leaf(0)))      # 0 = e - Log(exp e)
    if k == 1:
        return Leaf(0)
    return compact.nat_tree(k) if k > 0 else compact.neg_nat_tree(-k)


def to_eml(e, var_ids: dict) -> Node:
    """EML tree of an elementary expression (certified gadgets; principal
    branches except where a gadget's own domain excludes points)."""
    h = e[0]
    t = lambda x: to_eml(x, var_ids)                            # noqa: E731
    if h == "num":
        if isinstance(e[1], int) or float(e[1]).is_integer():
            return _int_tree(int(e[1]))
        raise Unsupported("non-integer literal")
    if h == "sym":
        if e[1] in var_ids:
            return Leaf(var_ids[e[1]])
        c = {"Pi": _PI, "ConstE": compact.e_tree, "ConstI": _I}.get(e[1])
        if c is None:
            raise Unsupported(e[1])
        return c()
    a = e[1:]
    if h == "Exp":
        return EML(t(a[0]), Leaf(0))
    if h == "Log":
        return compact.ln_tree(t(a[0]))
    if h == "Neg":
        return compact.neg_global_tree(t(a[0]))
    if h == "Add":
        out = t(a[0])
        for b in a[1:]:
            out = compact.add_global_tree(out, t(b))
        return out
    if h == "Sub":
        return compact.add_global_tree(t(a[0]), compact.neg_global_tree(t(a[1])))
    if h == "Mul":
        out = t(a[0])
        for b in a[1:]:
            out = compact.mul_tree(out, t(b))
        return out
    if h == "Div":
        return compact.div_tree(t(a[0]), t(a[1]))
    if h == "Pow":
        return EML(compact.mul_tree(t(a[1]), compact.ln_tree(t(a[0]))), Leaf(0))
    if h == "Sqrt":
        return compact.sqrt_tree(t(a[0]))
    if h in ("Sin", "Cos", "Tan", "Sinh", "Cosh", "Atan"):
        z = a[0]
        iz = ("Mul", ("sym", "ConstI"), z)
        ex = {"Sin": ("Div", ("Sub", ("Exp", iz), ("Exp", ("Neg", iz))), ("Mul", ("num", 2), ("sym", "ConstI"))),
              "Cos": ("Div", ("Add", ("Exp", iz), ("Exp", ("Neg", iz))), ("num", 2)),
              "Sinh": ("Div", ("Sub", ("Exp", z), ("Exp", ("Neg", z))), ("num", 2)),
              "Cosh": ("Div", ("Add", ("Exp", z), ("Exp", ("Neg", z))), ("num", 2)),
              "Tan": ("Div", ("Sin", z), ("Cos", z)),
              "Atan": ("Mul", ("Div", ("sym", "ConstI"), ("num", 2)),
                       ("Sub", ("Log", ("Sub", ("num", 1), iz)), ("Log", ("Add", ("num", 1), iz))))}[h]
        return t(ex)
    raise Unsupported(h)


def translate(entry: dict):
    """``[(lhs tree, rhs tree)]`` of an elementary ``Equal`` entry, or raise
    ``Unsupported`` (non-elementary head, integer variables, > 3 variables)."""
    f = entry["formula"]
    if f[0] != "Equal":
        raise Unsupported("not an equality")
    vars_ = entry.get("variables", [])
    asm = entry.get("assumptions", ())
    for v in vars_:
        d = _domain_of(v, asm)
        if d[0] in ("ZZGreaterEqual", "ZZLessEqual") or d == ("sym", "ZZ"):
            raise Unsupported("integer variable")
    if len(vars_) > 3:
        raise Unsupported("more than 3 variables")
    ids = {v: k + 1 for k, v in enumerate(vars_)}
    sides = [to_eml(s, ids) for s in f[1:]]
    return [(sides[0], s) for s in sides[1:]]


# ------------------------------------------------------------------ novelty screen

def screen(lhs: Node, rhs: Node) -> str:
    """'trivial mod 2 pi i' if both sides normalise to the same expression
    under exp(Log u) = u and Log(exp u) = u (mod 2 pi i); else 'non-trivial'."""
    from eml.vocab import formula
    a, _ = formula(lhs)
    b, _ = formula(rhs)
    return "trivial mod 2πi" if a == b else "non-trivial"


def size_report(t: Node) -> dict:
    from eml import vocab
    term = vocab.from_tree(t)
    return {"internals": vocab.size(term), "dag": vocab.dag_size(term)}
