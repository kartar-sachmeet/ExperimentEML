"""Operators acting on EML states: the non-commutative layer above ``eml``.

``eml(a, b) = exp(a) - Log(b)`` combines *values*, and values commute.  Quantum
mechanics needs operators that do not commute, and they appear one level up,
when expressions act on expressions:

* **apply** (substitution): ``f @ g = f(g)``.  Composition does not commute,
  and composing linear maps ``(v0, v1, ...) -> (sum c_k v_k, ...)`` is the
  matrix product.  So qubit gates are substitutions and a circuit is their
  composition.
* **derivative** ``D = d/dx``, and multiplication by ``x`` (``X``): ``[X, D] = -1``,
  i.e. ``[X, P] = i`` with ``P = -i D``.  Translation and modulation give the
  Weyl relation.

Expressions (``Expr``) are hash-consed DAGs over ``+ - * / exp log sqrt`` and
the raw gate ``eml``, with exact rational constants.  Derivatives and
substitutions are taken here, at the level of operations, where an exact zero
stays an exact zero; ``compile`` then turns an expression into one EML tree
with ``eml.transformer.Ops`` (default: total real arithmetic, exact through 0).
Differentiating *through* the insides of compact gadgets instead
(``dual.derivative_tree`` applied twice) meets subexpressions that are constant
on whole regions of the plane, whose derivative is 0 there, and the compact
gadgets exclude 0.

``compile`` is a homomorphism for substitution: compiling ``f @ g`` gives the
same circuit as substituting the compiled ``g`` into the compiled ``f``
(tested), so "apply" is a structural operation on EML trees themselves.
"""
from __future__ import annotations

from fractions import Fraction

from eml import compact as C, transformer as T
from eml.constants import log_template
from eml.tree import EML, Leaf, Node

# ------------------------------------------------------------------ expressions


class Expr:
    """A hash-consed expression node.  Build with the module functions."""

    __slots__ = ("op", "args", "val", "__weakref__")
    _table: dict = {}

    def __new__(cls, op, args=(), val=None):
        key = (op, tuple(id(a) for a in args), val)
        e = cls._table.get(key)
        if e is None:
            e = object.__new__(cls)
            e.op, e.args, e.val = op, tuple(args), val
            cls._table[key] = e
        return e

    def __repr__(self):
        return show(self)

    # operator sugar
    def __add__(self, o):
        return NotImplemented if not isinstance(o, (Expr, int, float, Fraction)) else add(self, lift(o))

    def __radd__(self, o):
        return NotImplemented if not isinstance(o, (Expr, int, float, Fraction)) else add(lift(o), self)

    def __sub__(self, o):
        return NotImplemented if not isinstance(o, (Expr, int, float, Fraction)) else sub(self, lift(o))

    def __rsub__(self, o):
        return NotImplemented if not isinstance(o, (Expr, int, float, Fraction)) else sub(lift(o), self)

    def __mul__(self, o):
        return NotImplemented if not isinstance(o, (Expr, int, float, Fraction)) else mul(self, lift(o))

    def __rmul__(self, o):
        return NotImplemented if not isinstance(o, (Expr, int, float, Fraction)) else mul(lift(o), self)

    def __truediv__(self, o):
        return NotImplemented if not isinstance(o, (Expr, int, float, Fraction)) else div(self, lift(o))

    def __neg__(self): return neg(self)


def const(q) -> Expr:
    return Expr("const", (), Fraction(q))


def var(name: str) -> Expr:
    return Expr("var", (), name)


def lift(o) -> Expr:
    return o if isinstance(o, Expr) else const(o)


ZERO, ONE = const(0), const(1)


def _c(e):
    return e.val if e.op == "const" else None


def add(a, b):
    if _c(a) == 0: return b
    if _c(b) == 0: return a
    if _c(a) is not None and _c(b) is not None: return const(a.val + b.val)
    if b.op == "neg": return sub(a, b.args[0])
    return Expr("add", (a, b))


def sub(a, b):
    if _c(b) == 0: return a
    if _c(a) == 0: return neg(b)
    if a is b: return ZERO
    if _c(a) is not None and _c(b) is not None: return const(a.val - b.val)
    if b.op == "neg": return add(a, b.args[0])
    return Expr("sub", (a, b))


def neg(a):
    if _c(a) is not None: return const(-a.val)
    if a.op == "neg": return a.args[0]
    return Expr("neg", (a,))


def mul(a, b):
    if _c(a) == 0 or _c(b) == 0: return ZERO
    if _c(a) == 1: return b
    if _c(b) == 1: return a
    if _c(a) == -1: return neg(b)
    if _c(b) == -1: return neg(a)
    if _c(a) is not None and _c(b) is not None: return const(a.val * b.val)
    if a.op == "neg": return neg(mul(a.args[0], b))
    if b.op == "neg": return neg(mul(a, b.args[0]))
    if _c(b) is not None: a, b = b, a            # constants first
    if _c(a) is not None and b.op == "mul" and _c(b.args[0]) is not None:
        return mul(const(a.val * b.args[0].val), b.args[1])
    if a is b and a.op == "sqrt": return a.args[0]
    return Expr("mul", (a, b))


def div(a, b):
    if _c(b) == 0: raise ZeroDivisionError("division by the exact constant 0")
    if _c(a) == 0: return ZERO
    if _c(b) == 1: return a
    if _c(a) is not None and _c(b) is not None: return const(a.val / b.val)
    if a.op == "neg": return neg(div(a.args[0], b))
    return Expr("div", (a, b))


def exp(a):
    if _c(a) == 0: return ONE
    if a.op == "log": return a.args[0]
    return Expr("exp", (a,))


def log(a):
    if _c(a) == 1: return ZERO
    return Expr("log", (a,))


def sqrt(a):
    if _c(a) is not None and a.val >= 0:
        r = a.val
        n, d = r.numerator, r.denominator
        rn, rd = int(n ** 0.5 + 0.5), int(d ** 0.5 + 0.5)
        if rn * rn == n and rd * rd == d: return const(Fraction(rn, rd))
    return Expr("sqrt", (a,))


def gate(a, b):
    """The raw operator ``eml(a, b) = exp(a) - Log(b)``."""
    return Expr("eml", (a, b))


def from_tree(t: Node, leaves: dict | None = None) -> Expr:
    """An EML tree as an expression of raw gates (leaf 1 -> 1, variables by name)."""
    leaves = leaves or {}
    memo: dict = {}
    stack = [(t, False)]
    while stack:
        u, ready = stack.pop()
        if id(u) in memo:
            continue
        if isinstance(u, Leaf):
            memo[id(u)] = ONE if u.id == 0 else leaves.get(u.id, var({1: "x", 2: "y", 3: "z"}.get(u.id, f"l{u.id}")))
        elif ready:
            memo[id(u)] = gate(memo[id(u.left)], memo[id(u.right)])
        else:
            stack += [(u, True), (u.right, False), (u.left, False)]
    return memo[id(t)]


# ------------------------------------------------------------------ traversal helpers

def _postorder(roots):
    seen, out = set(), []
    stack = [(r, False) for r in reversed(roots)]
    while stack:
        e, ready = stack.pop()
        if ready:
            out.append(e)
            continue
        if id(e) in seen:
            continue
        seen.add(id(e))
        stack.append((e, True))
        stack += [(a, False) for a in reversed(e.args)]
    return out


def _rebuild(e, args):
    op = e.op
    if op in ("const", "var"): return e
    f = {"add": add, "sub": sub, "neg": neg, "mul": mul, "div": div, "exp": exp,
         "log": log, "sqrt": sqrt, "eml": gate}[op]
    return f(*args)


def substitute(e: Expr, sigma: dict) -> Expr:
    """``e`` with every ``var(name)`` replaced by ``sigma[name]`` (simultaneous)."""
    memo: dict = {}
    for u in _postorder([e]):
        if u.op == "var":
            memo[id(u)] = lift(sigma.get(u.val, u))
        else:
            memo[id(u)] = _rebuild(u, [memo[id(a)] for a in u.args])
    return memo[id(e)]


def derivative(e: Expr, wrt: str = "x") -> Expr:
    """``d e / d wrt`` with the usual rules; ``eml``: ``exp(a) a' - b'/b``."""
    d: dict = {}
    for u in _postorder([e]):
        op, A = u.op, u.args
        da = [d[id(a)] for a in A]
        if op == "const": r = ZERO
        elif op == "var": r = ONE if u.val == wrt else ZERO
        elif op == "add": r = add(*da)
        elif op == "sub": r = sub(*da)
        elif op == "neg": r = neg(da[0])
        elif op == "mul": r = add(mul(da[0], A[1]), mul(A[0], da[1]))
        elif op == "div":
            r = (div(da[0], A[1]) if da[1] is ZERO
                 else div(sub(mul(da[0], A[1]), mul(A[0], da[1])), mul(A[1], A[1])))
        elif op == "exp": r = mul(u, da[0])
        elif op == "log": r = div(da[0], A[0])
        elif op == "sqrt": r = div(da[0], mul(const(2), u))
        elif op == "eml": r = sub(mul(exp(A[0]), da[0]), div(da[1], A[1]))
        else: raise ValueError(op)
        d[id(u)] = r
    return d[id(e)]


def size(e: Expr) -> int:
    return sum(1 for u in _postorder([e]) if u.op not in ("const", "var"))


def show(e: Expr, limit: int = 400) -> str:
    sym = {"add": "+", "sub": "-", "mul": "*", "div": "/"}
    memo: dict = {}
    for u in _postorder([e]):
        a = [memo[id(x)] for x in u.args]
        if u.op == "const": s = str(u.val)
        elif u.op == "var": s = u.val
        elif u.op in sym: s = f"({a[0]} {sym[u.op]} {a[1]})"
        elif u.op == "neg": s = f"-{a[0]}"
        else: s = f"{u.op}({', '.join(a)})"
        memo[id(u)] = s if len(s) < limit else s[:limit] + "…"
    return memo[id(e)]


# ------------------------------------------------------------------ compile to EML

class Compiler:
    """Expressions -> EML trees through ``eml.transformer.Ops`` (memoised, so the
    compiled trees share every repeated subexpression).

    ``ops`` defaults to total real arithmetic: exact at 0 for real values, with
    ``div`` and ``sqrt`` needing a positive denominator / argument.  Pass
    ``T.Ops("real", "compact")`` for complex values (compact gadgets exclude 0)."""

    def __init__(self, ops: T.Ops | None = None, leaves: dict | None = None):
        self.ops = ops or T.Ops()
        self.leaves = leaves or {}
        self.memo: dict = {}

    def leaf(self, name: str) -> Node:
        """Every named variable becomes an input leaf ``v{k}`` (in order of first use)."""
        if name not in self.leaves:
            self.leaves[name] = T.inp(len(self.leaves))
        return self.leaves[name]

    def env(self, values: dict) -> dict:
        """``{name: value}`` -> the ``{"v{k}": value}`` that ``Compiled.evaluate`` takes."""
        return {f"v{self.leaves[n].id - T.INPUT_BASE}": v for n, v in values.items() if n in self.leaves}

    def const(self, q: Fraction) -> Node:
        p = T.const(abs(q.numerator), q.denominator) if q != 0 else T.const(0)
        return self.ops.sub(T.const(0), p) if q < 0 else p

    def __call__(self, e: Expr) -> Node:
        o = self.ops
        for u in _postorder([e]):
            if id(u) in self.memo:
                continue
            a = [self.memo[id(x)] for x in u.args]
            op = u.op
            if op == "const": t = Leaf(0) if u.val == 1 else self.const(u.val)
            elif op == "var": t = self.leaf(u.val)
            elif op == "add": t = o.add(*a)
            elif op == "sub": t = o.sub(*a)
            elif op == "neg": t = o.sub(T.const(0), a[0])
            elif op == "mul": t = o.mul(*a)
            elif op == "div": t = o.div(*a)
            elif op == "exp": t = o.exp(a[0])
            elif op == "log": t = log_template(a[0])
            elif op == "sqrt": t = o.sqrt(a[0])
            elif op == "eml": t = EML(a[0], a[1])
            else: raise ValueError(op)
            self.memo[id(u)] = t
        return self.memo[id(e)]


def evaluate(exprs, values: dict, prec: int = 256, target: float = 1e-40, ops: T.Ops | None = None,
             max_prec: int | None = None):
    """Compile ``exprs`` into one shared circuit and evaluate them as Arb balls
    (``Compiled.evaluate``: constants audited against the branch-exact evaluator,
    precision doubled until every radius is below ``target``, up to ``max_prec``).
    Total multiplication exponentiates its factors, so values in the thousands
    need thousands of bits.
    Returns ``(balls, compiled, compiler)``."""
    comp = Compiler(ops)
    trees = [comp(e) for e in exprs]
    cp = T.Compiled(trees)
    balls, _ = cp.evaluate(comp.env(values), prec, target=target, max_prec=max_prec)
    return balls, cp, comp


def substitute_tree(t: Node, sigma: dict) -> Node:
    """Tree-level apply: replace variable leaves (by leaf id) with trees."""
    memo: dict = {}
    stack = [(t, False)]
    while stack:
        u, ready = stack.pop()
        if id(u) in memo:
            continue
        if isinstance(u, Leaf):
            memo[id(u)] = sigma.get(u.id, u)
        elif ready:
            memo[id(u)] = EML(memo[id(u.left)], memo[id(u.right)])
        else:
            stack += [(u, True), (u.right, False), (u.left, False)]
    return memo[id(t)]


# ------------------------------------------------------------------ operators on states

X_VAR = var("x")


def X(f: Expr) -> Expr:
    """Position: multiply by ``x``."""
    return mul(X_VAR, f)


def D(f: Expr) -> Expr:
    """``d/dx``; momentum is ``P = -i D``."""
    return derivative(f, "x")


def translate(f: Expr, a) -> Expr:
    """``(T_a f)(x) = f(x - a)``: an apply."""
    return substitute(f, {"x": sub(X_VAR, lift(a))})


def boost(f: Expr, b) -> Expr:
    """``(B_b f)(x) = exp(b x) f(x)``, the real form of modulation (``b -> i b``)."""
    return mul(exp(mul(lift(b), X_VAR)), f)


SQRT2 = sqrt(const(2))


def raise_(f: Expr) -> Expr:
    """``a+ = (x - d/dx) / sqrt 2``."""
    return div(sub(X(f), D(f)), SQRT2)


def lower(f: Expr) -> Expr:
    """``a = (x + d/dx) / sqrt 2``."""
    return div(add(X(f), D(f)), SQRT2)


def hamiltonian(f: Expr) -> Expr:
    """``H = (x^2 - d^2/dx^2) / 2``."""
    return div(sub(X(X(f)), D(D(f))), const(2))


GROUND = exp(neg(div(mul(X_VAR, X_VAR), const(2))))     # exp(-x^2/2)


def oscillator_states(n: int) -> list:
    """``psi_k = (x - d/dx)^k psi_0 = H_k(x) exp(-x^2/2)`` for ``k <= n``
    (physicists' Hermite polynomials; ``(sqrt 2)^k a+^k psi_0``, integer constants only)."""
    out = [GROUND]
    for _ in range(n):
        f = out[-1]
        out.append(sub(X(f), D(f)))
    return out


# ------------------------------------------------------------------ qubits: linear maps as substitutions

class Linear:
    """A linear map on ``n`` amplitudes ``v0..v{n-1}``: ``rows[k]`` is the k-th
    output as an expression in the inputs.  ``A @ B`` composes by substitution
    (first ``B``, then ``A``), which is the matrix product."""

    def __init__(self, rows):
        self.rows = list(rows)
        self.n = len(self.rows)

    @classmethod
    def matrix(cls, M):
        n = len(M)
        vs = [var(f"v{k}") for k in range(n)]
        rows = []
        for r in M:
            acc = ZERO
            for c, v in zip(r, vs):
                acc = add(acc, mul(lift(c), v))
            rows.append(acc)
        return cls(rows)

    def __call__(self, state):
        sigma = {f"v{k}": s for k, s in enumerate(state)}
        return [substitute(r, sigma) for r in self.rows]

    def __matmul__(self, other: "Linear") -> "Linear":
        return Linear(self(other.rows))

    def coefficients(self):
        """The matrix, read back by differentiating each row by each input."""
        return [[derivative(r, f"v{k}") for k in range(self.n)] for r in self.rows]


H1 = [[SQRT2 / 2, SQRT2 / 2], [SQRT2 / 2, -SQRT2 / 2]]
X1 = [[0, 1], [1, 0]]
Z1 = [[1, 0], [0, -1]]
I1 = [[1, 0], [0, 1]]


def kron(A, B):
    return [[mul(lift(a), lift(b)) for a in ra for b in rb] for ra in A for rb in B]


CNOT = [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1], [0, 0, 1, 0]]


def expectation(state, op: Linear) -> Expr:
    """``<psi| O |psi>`` for real amplitudes."""
    out = op(state)
    acc = ZERO
    for s, o in zip(state, out):
        acc = add(acc, mul(s, o))
    return acc


def chsh(state, A0, A1, B0, B1) -> Expr:
    """``E(A0,B0) + E(A0,B1) + E(A1,B0) - E(A1,B1)`` with ``E(A,B) = <A (x) B>``."""
    E = lambda A, B: expectation(state, Linear.matrix(kron(A, B)))     # noqa: E731
    return sub(add(add(E(A0, B0), E(A0, B1)), E(A1, B0)), E(A1, B1))
