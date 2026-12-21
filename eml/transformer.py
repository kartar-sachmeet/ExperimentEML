"""Transformer arithmetic as EML circuits.

Every operation of a transformer block (sums and products for the matrix
multiplications, softmax, layer norm, GELU in its tanh form) is built from
the certified gadgets of ``eml.compact`` and the operator ladder, over input
leaves ``v0, v1, ...`` (activations and weights alike).  A block is one DAG
of ``eml`` gates; its size is what one hardware ``eml`` gate
(``hardware/eml_gate.py``) has to evaluate.

GELU uses the tanh form, ``x/2 (1 + tanh(k(x + 0.044715 x^3)))`` with
``k = sqrt(2/pi)``, compiled as ``x / (1 + exp(-2k(x + 0.044715 x^3)))``
(``EML.Transformer.gelu_spec`` certifies the compact recipe;
``geluTotal_spec`` certifies the total recipe for all real activations).
The default total real arithmetic has separately bound Lean contracts for
addition, subtraction, multiplication, division with a positive denominator,
and square root of a positive value. The full block is checked numerically.
These exact contracts do not supply a finite-precision error bound.

Evaluation compiles the roots into an ``eml.circuit.Circuit`` once
(``Compiled``): constants (such as ``pi``, which passes through ``Log(-1)``)
take branch-exact values from ``eml.exact_eval`` once per circuit, and
input-dependent gates are evaluated in Arb ball arithmetic, so each output is
a rigorous enclosure of the circuit's exact value at the given inputs.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from functools import lru_cache

import mpmath as mp

from eml import compact as C, dictionary as D, ladder as LD
from eml.circuit import Circuit
from eml import exact_eval as B
from eml.constants import log_template
from eml.lawlib import VAR_SYMS
from eml.tree import EML, LEAF_SYMBOLS, Leaf, Node

INPUT_BASE = 100


@dataclass(frozen=True)
class InputLeaf(Leaf):
    """An input slot ``v{id - INPUT_BASE}``: activations and weights, beyond
    the three variables of the core grammar (not Gödel-encodable)."""

    def __post_init__(self) -> None:
        if self.id < INPUT_BASE:
            raise ValueError("input leaves start at INPUT_BASE")


def inp(i: int) -> Leaf:
    """Input leaf ``v{i}`` (registered with the evaluators and ``vocab``)."""
    sym = f"v{i}"
    LEAF_SYMBOLS[INPUT_BASE + i] = sym
    VAR_SYMS[INPUT_BASE + i] = sym
    return InputLeaf(INPUT_BASE + i)


def _int(k: int) -> Node:
    """``dictionary._int`` without building the unary ``5k - 1`` circuit for large
    ``k`` (it is never the smaller one there, and costs ~5k nodes to build)."""
    return D._binary(k) if k >= 1000 else D._int(k)


@lru_cache(maxsize=None)
def const(p: int, q: int = 1) -> Node:
    """The rational ``p/q`` from binary integer circuits (shared across calls)."""
    t = _int(p)
    return t if q == 1 else C.div_tree(t, _int(q))


# ------------------------------------------------------------------ operations

class Ops:
    """Real arithmetic, including exact zeros, by default.

    ``arithmetic='compact'`` retains the smaller experimental gadgets with
    excluded points. In total mode division and square root require positive
    denominators and radicands, as supplied by transformer operations.
    """

    def __init__(self, add: str = "total", arithmetic: str = "total"):
        if add not in {"real", "total"} or arithmetic not in {"compact", "total"}:
            raise ValueError("expected add='real'/'total', arithmetic='compact'/'total'")
        if arithmetic == "total" and add != "total":
            raise ValueError("total arithmetic requires total addition")
        self.add_kind = add
        self.arithmetic = arithmetic
        self._k = None

    def add(self, a, b):
        return C.add_real_tree(a, b) if self.add_kind == "real" else LD.add_total(a, b)

    def sub(self, a, b):
        return LD.sub_total(a, b)

    def mul(self, a, b):
        if self.arithmetic == "compact":
            return C.mul_tree(a, b)
        # a = exp(a) - (exp(a) - a); both terms are strictly positive.
        # Using lifted subtraction avoids exp(product) cancellation in the
        # older RealArithmetic tree while keeping every logarithm nonzero.
        p, r = self.exp(a), self.exp(b)
        q, s = self.sub(p, a), self.sub(r, b)
        def positive_product(x, y):
            return self.exp(self.add(log_template(x), log_template(y)))
        return self.add(self.sub(self.sub(positive_product(p, r), positive_product(p, s)),
                                 positive_product(q, r)), positive_product(q, s))

    def div(self, a, b):
        if self.arithmetic == "compact":
            return C.div_tree(a, b)
        p = self.exp(a)
        q = self.sub(p, a)
        lb = log_template(b)
        # Divide the positive decomposition directly. Multiplication by
        # 1/b would exponentiate a very large number when b is small.
        return self.sub(self.exp(self.sub(log_template(p), lb)),
                        self.exp(self.sub(log_template(q), lb)))

    def exp(self, a):
        return EML(a, Leaf(0))

    def sqrt(self, a):
        if self.arithmetic == "compact":
            return LD.sqrt_pos(a)
        return self.exp(self.mul(const(1, 2), log_template(a)))

    def sum(self, xs):
        out = xs[0]
        for x in xs[1:]:
            out = self.add(out, x)
        return out

    def dot(self, xs, ys):
        return self.sum([self.mul(x, y) for x, y in zip(xs, ys)])

    def matvec(self, W, xs):
        return [self.dot(row, xs) for row in W]

    def softmax(self, xs):
        es = [self.exp(x) for x in xs]
        s = self.sum(es)
        return [self.div(e, s) for e in es]

    def layernorm(self, xs, gamma, beta, eps=(1, 100000)):
        n = const(len(xs))
        mu = self.div(self.sum(xs), n)
        d = [self.sub(x, mu) for x in xs]
        var = self.div(self.sum([self.mul(t, t) for t in d]), n)
        std = self.sqrt(self.add(var, const(*eps)))
        if self.arithmetic == "compact":
            inv = self.div(Leaf(0), std)
            return [self.add(self.mul(self.mul(g, t), inv), b) for g, t, b in zip(gamma, d, beta)]
        return [self.add(self.mul(g, self.div(t, std)), b) for g, t, b in zip(gamma, d, beta)]

    def gelu(self, x):
        """``x / (1 + exp(-2k (x + 0.044715 x^3)))`` (``geluTree``)."""
        if self._k is None:
            k = self.sqrt(self.div(_int(2), C.pi_compact_tree()))
            self._k = (self.mul(C.neg_nat_tree(2), k), const(8943, 200000))
        c, a = self._k
        if self.arithmetic == "compact":
            inner = C.mul_tree(x, C.plus_one_tree(C.mul_tree(a, C.square_tree(x))))
            return C.div_tree(x, C.exp_plus_one_tree(C.mul_tree(c, inner)))
        inner = self.mul(x, self.add(Leaf(0), self.mul(a, self.mul(x, x))))
        return self.div(x, C.exp_plus_one_tree(self.mul(c, inner)))

    def attention(self, X, Wq, Wk, Wv, Wo):
        """Single-head self-attention over the rows of ``X``."""
        Q = [self.matvec(Wq, x) for x in X]
        K = [self.matvec(Wk, x) for x in X]
        V = [self.matvec(Wv, x) for x in X]
        return [self.matvec(Wo, row) for row in self.scaled_dot_product(Q, K, V)]

    def scaled_dot_product(self, Q, K, V, bias=None):
        """One raw Q/K/V head, including rectangular cached queries.

        Bias entries are finite EML nodes or None for masked pairs. Omit masked
        pairs entirely, since negative infinity is not a real circuit input.
        A fully masked row has zero output, as in PyTorch SDPA.
        """
        if not Q or not K or not V or len(K) != len(V):
            raise ValueError("expected non-empty queries and matching keys and values")
        d, dv = len(Q[0]), len(V[0])
        if (not d or not dv or any(len(row) != d for row in (*Q, *K))
                or any(len(row) != dv for row in V)):
            raise ValueError("invalid head dimensions")
        if bias is not None and (len(bias) != len(Q) or any(len(row) != len(K) for row in bias)):
            raise ValueError("expected one bias entry per query and key")
        scale = self.sqrt(const(d))
        out = []
        for i, q in enumerate(Q):
            active = [j for j in range(len(K)) if bias is None or bias[i][j] is not None]
            if not active:
                out.append([const(0)] * dv)
                continue
            scores = [self.div(self.dot(q, K[j]), scale) for j in active]
            if bias is not None:
                scores = [self.add(score, bias[i][j]) for score, j in zip(scores, active)]
            weights = self.softmax(scores)
            out.append([self.dot(weights, [V[j][c] for j in active]) for c in range(dv)])
        return out

    def block(self, X, P):
        """Pre-LN transformer block: ``x + Attn(LN(x))``, then ``+ MLP(LN(.))``."""
        h = [self.layernorm(x, P["g1"], P["b1"]) for x in X]
        a = self.attention(h, P["Wq"], P["Wk"], P["Wv"], P["Wo"])
        X = [[self.add(x, y) for x, y in zip(xr, ar)] for xr, ar in zip(X, a)]
        h = [self.layernorm(x, P["g2"], P["b2"]) for x in X]
        m = [self.matvec(P["W2"], [self.gelu(t) for t in self.matvec(P["W1"], r)]) for r in h]
        return [[self.add(x, y) for x, y in zip(xr, mr)] for xr, mr in zip(X, m)]


# ------------------------------------------------------------------ evaluation and size
#
# Roots are compiled once into an ``eml.circuit.Circuit`` (flat hash-consed
# arrays; the structure of a block does not depend on its input values, so one
# compilation serves every trial).  Input-independent nodes (constants such as
# ``pi``, which passes through ``Log(-1)``) take branch-exact values from the
# exact forms of ``eml.exact_eval``, once per circuit and precision, as Arb
# balls.  Input-dependent gates are evaluated in Arb ball arithmetic with the
# principal ``Log``; any of their ``Log`` arguments whose ball meets the
# negative real axis is reported, with the structural check of
# ``Circuit.cut_sites_safe``.

AMBIGUOUS_CONSTANTS = [0]


def _mp_to_arb(x):
    """The exact value of a real number as an Arb ball of radius 0.  mpmath
    values are taken as they are (``mp.mpf(x)`` would re-round them to the
    current mpmath precision)."""
    from flint import arb
    if isinstance(x, int):
        return arb(x)
    if not isinstance(x, mp.mpf):
        with mp.workprec(64):
            x = mp.mpf(x)                  # floats are exact at 53 bits
    if x == 0:
        return arb(0)
    if not mp.isfinite(x):
        raise ValueError(f"non-finite input {x}")
    sign, man, exp, _ = x._mpf_            # x.man is unsigned: the sign is separate
    return arb(-int(man) if sign else int(man)) * arb(2) ** int(exp)


def _to_acb(z):
    from flint import acb
    if isinstance(z, mp.mpc):
        return acb(_mp_to_arb(z.real), _mp_to_arb(z.imag))
    if isinstance(z, complex):
        return acb(_mp_to_arb(z.real), _mp_to_arb(z.imag))
    return acb(_mp_to_arb(z))


class Compiled:
    """Roots compiled into one circuit, with exact constants cached per precision."""

    def __init__(self, roots):
        self.c = c = Circuit()
        memo: dict = {}
        self.roots = [c.from_tree(r, memo) for r in roots]
        self.reach = c.reachable(*self.roots)
        dep = [False] * len(c)
        for i in range(len(c)):
            l = c.left[i]
            dep[i] = (-l - 1) >= INPUT_BASE if l < 0 else (dep[l] or dep[c.right[i]])
        self.input_dependent = dep
        self.dep_nodes = {i for i in self.reach if dep[i]}
        par_dep = set()
        for i in self.dep_nodes:
            if c.left[i] >= 0:
                par_dep.update((c.left[i], c.right[i]))
        self.frontier = {i for i in self.reach if not dep[i] and (i in par_dep or i in self.roots)}
        self.gates = sum(1 for i in self.reach if c.left[i] >= 0)
        self._known: dict = {}
        self.branch_corrected = 0
        self.constant_cut_sites = 0
        self.last_prec = None

    def constants(self, prec: int) -> dict:
        """Balls for the constant nodes that feed input-dependent gates (or are roots).

        Constants are evaluated in Arb like everything else, so exact values
        (the leaf 1) stay exact.  A constant ``Log`` whose argument's ball meets
        the negative real axis is taken on the principal side (right when the
        argument is exactly on the axis, as for ``L(-1) = -pi i``).  Each
        frontier ball is audited against the branch-exact forms of
        ``eml.exact_eval``; a ball that misses the exact value is replaced by it
        (``branch_corrected``), and constants whose exact branches disagree are
        counted in ``AMBIGUOUS_CONSTANTS``.
        """
        if prec in self._known:
            return self._known[prec]
        from flint import ctx as fctx
        const_nodes = {i for i in self.reach if not self.input_dependent[i]}
        balls, sites = self.c.evaluate_ball(prec, only=const_nodes)
        exact = self._exact_frontier(int(prec / 3.32) + 20)
        old, fctx.prec = fctx.prec, prec
        try:
            out = {}
            for i in self.frontier:
                z, rad = exact[i]
                e = _to_acb(z)
                e = e + type(e)(type(e.real)(0, rad), type(e.real)(0, rad))
                if balls[i] is not None and balls[i].overlaps(e):
                    out[i] = balls[i]
                else:
                    out[i] = e
                    self.branch_corrected += 1
        finally:
            fctx.prec = old
        self.constant_cut_sites = len(sites)
        self._known[prec] = out
        return out

    def _exact_frontier(self, dps: int) -> dict:
        """Branch-exact value (and an error radius) of every frontier constant."""
        c, dep = self.c, self.input_dependent
        out = {}
        with mp.workdps(dps):
            ctx = {"env": {}, "tol": mp.mpf(10) ** (10 - dps), "forms": {},
                   "term_k": {}, "cut": [0, 0]}
            forms: dict = {}

            def interned(v):
                # Exact forms nest once per gate; intern them so hashing a
                # shared form never expands its whole expression.
                v.key = forms.setdefault(v.key, len(forms))
                return v

            memo: dict = {}
            for i in sorted(self.reach):
                if dep[i]:
                    continue
                l, r = c.left[i], c.right[i]
                if l < 0:
                    memo[i] = [interned(B._leaf_v(Leaf(-l - 1), ctx))]
                    continue
                res = {}
                for a in memo[l]:
                    if abs(a.value.real) > B.MAX_EXP_ARG:
                        raise OverflowError("exp argument out of range")
                    e = B._exp(a, ctx)
                    for b in memo[r]:
                        for g, _ in B._log(b, ctx):
                            v = B._make(e.value - g.value,
                                        B._add((1, e.terms), (-1, g.terms)), e.n - g.n, ctx)
                            res[interned(v).key] = v
                if len(res) > B.MAX_BRANCHES:
                    raise B.Ambiguous("too many constant branch combinations")
                memo[i] = list(res.values())
            tol = mp.mpf(10) ** (10 - dps)
            for i in self.frontier:
                vals = [v.value for v in memo[i]]
                # A constant *intermediate* can sit on an unresolved branch (Log of a
                # negative constant inside a gadget that exponentiates it afterwards);
                # the first branch is used and the case counted.
                if any(abs(v - vals[0]) > tol * (1 + abs(vals[0])) for v in vals[1:]):
                    AMBIGUOUS_CONSTANTS[0] += 1
                out[i] = (vals[0], float(mp.mpf(10) ** (15 - dps) * (1 + abs(vals[0]))))
        return out

    def evaluate(self, env: dict, prec: int, target: float | None = None, max_prec: int | None = None):
        """Arb balls at the roots for ``env`` (``{"v0": ..., ...}``) and the
        input-dependent cut sites.

        Deep exp/Log chains lose bits, so the precision adapts: starting at
        ``prec``, it doubles (up to ``max_prec``, default ``8 * prec``) until no
        ``Log`` argument's ball contains 0 and every output radius is at most
        ``target`` relative to ``max(1, |value|)`` (default ``2^(-prec/2)``).
        The precision used is in ``last_prec``.
        """
        from flint import ctx as fctx
        target = 2.0 ** (-prec / 2) if target is None else target
        max_prec = 8 * prec if max_prec is None else max_prec
        p = prec
        while True:
            old, fctx.prec = fctx.prec, p
            try:
                envid = {INPUT_BASE + int(k[1:]): _to_acb(v) for k, v in env.items()}
            finally:
                fctx.prec = old
            try:
                vals, sites = self.c.evaluate_ball(p, env=envid, known=self.constants(p),
                                                   only=self.dep_nodes)
                out = [vals[r] for r in self.roots]
                if all(float(z.rad()) <= target * max(1.0, abs(complex(z.mid()))) for z in out):
                    self.last_prec = p
                    return out, sites
                failure = "output radius above target"
            except ZeroDivisionError as e:
                failure = str(e)
            if 2 * p > max_prec:
                raise ArithmeticError(f"no certificate up to {p} bits: {failure}")
            p *= 2


def _from_ball(z, digits: int):
    return mp.mpc(z.real.mid().str(digits, radius=False), z.imag.mid().str(digits, radius=False))


def evaluate(roots, env: dict):
    """Values of the root nodes at ``env`` (``{"v0": ..., ...}``), at the
    current mpmath precision, via ``Compiled`` and Arb."""
    balls, _ = Compiled(roots).evaluate(env, int(mp.mp.dps * 3.33) + 20)
    return [_from_ball(z, mp.mp.dps + 5) for z in balls]


def gates(roots) -> int:
    """Distinct ``eml`` gates in the shared circuit of all roots."""
    return Compiled(roots).gates


# ------------------------------------------------------------------ float reference

def ref_gelu(x):
    return 0.5 * x * (1 + math.tanh(math.sqrt(2 / math.pi) * (x + 0.044715 * x ** 3)))


def ref_layernorm(xs, g, b, eps=1e-5):
    mu = sum(xs) / len(xs)
    var = sum((x - mu) ** 2 for x in xs) / len(xs)
    return [gi * (x - mu) / math.sqrt(var + eps) + bi for x, gi, bi in zip(xs, g, b)]


def ref_softmax(xs):
    es = [math.exp(x) for x in xs]
    return [e / sum(es) for e in es]


def ref_matvec(W, xs):
    return [sum(w * x for w, x in zip(row, xs)) for row in W]


def ref_attention(X, Wq, Wk, Wv, Wo):
    d = len(Wq)
    Q, K, V = ([ref_matvec(W, x) for x in X] for W in (Wq, Wk, Wv))
    out = []
    for q in Q:
        a = ref_softmax([sum(qi * ki for qi, ki in zip(q, k)) / math.sqrt(d) for k in K])
        ctx = [sum(a[j] * V[j][c] for j in range(len(X))) for c in range(d)]
        out.append(ref_matvec(Wo, ctx))
    return out


def ref_block(X, P):
    h = [ref_layernorm(x, P["g1"], P["b1"]) for x in X]
    a = ref_attention(h, P["Wq"], P["Wk"], P["Wv"], P["Wo"])
    X = [[x + y for x, y in zip(xr, ar)] for xr, ar in zip(X, a)]
    h = [ref_layernorm(x, P["g2"], P["b2"]) for x in X]
    m = [ref_matvec(P["W2"], [ref_gelu(t) for t in ref_matvec(P["W1"], r)]) for r in h]
    return [[x + y for x, y in zip(xr, mr)] for xr, mr in zip(X, m)]
