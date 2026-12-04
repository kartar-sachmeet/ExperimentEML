"""SU(n) group elements compiled entirely into EML gates.

``eml.lie`` builds each one-parameter subgroup ``exp(i t lambda_k)`` as an EML
circuit and multiplies the matrices in Arb.  Here the products are compiled too:
``U(theta) = prod_k exp(i theta_k lambda_k)`` becomes one circuit whose outputs
are the real and imaginary parts of every entry.

* **Real pairs.** A complex entry is a pair of real circuits (Re, Im), so the
  zero-safe *total* real gadgets of ``eml.transformer.Ops`` apply (Lean
  contracts ``addTotal_spec``, ``mulTotal_spec``); the compact complex gadgets
  exclude 0, and the matrices are full of zeros.
* **Exact constants at compile time.** Exact 0, +1, -1 cost no gates; each
  factor touches two rows/columns, so most of the ``n^3`` terms vanish.

Reductions (each a switch, measured by ``experiments/lie_compile.py``):

* ``signs``: real values carry a symbolic sign, so ``-x`` is free and
  ``a + (-b)`` becomes one subtraction (instead of ``0 - x`` gates).
* ``merge_diag``: the diagonal factors commute; their product is
  ``diag(exp(i phi_j))`` with ``phi_j = sum_l c_jl theta_l``, one phase per slot
  (additions in the exponent instead of matrix products).
* ``pos_mul``: multiplication by a factor known to be positive (the constants,
  and ``cos t`` when ``|t| < pi/2``) splits only the other factor,
  ``x p = exp(x + log p) - exp(log(e^x - x) + log p)``, instead of both.
  This puts the circuit's domain at ``|theta_k| < pi/2`` for the off-diagonal
  parameters: a neighbourhood of the identity.
* ``gauss``: ``(a + bi)(c + di)`` with three real multiplications,
  ``k1 = c(a + b), k2 = a(d - c), k3 = b(c + d)``, re ``k1 - k3``, im ``k1 + k2``.

The trigonometric entries use ``ladder.cos_z`` / ``ladder.sin_z`` (complex
gadgets evaluated at real arguments), whose inner ``Log`` can sit on the
negative real axis: those sites rely on the principal branch and are reported.
"""
from __future__ import annotations

from dataclasses import dataclass

from eml import compact as C, ladder as LD, transformer as T
from eml.constants import log_template as L
from eml.dictionary import _int
from eml.lie import gell_mann
from eml.tree import EML, Leaf, Node

ONE = "1"


@dataclass(frozen=True)
class Options:
    signs: bool = False
    merge_diag: bool = False
    pos_mul: bool = False
    gauss: bool = False


class RealArith:
    """Real values: ``None`` (exact 0) or ``(sign, x)`` with ``x`` a tree or ``ONE``."""

    def __init__(self, opt: Options):
        self.o, self.ops = opt, T.Ops()
        self.zero = T.const(0)

    def node(self, v) -> Node:
        if v is None:
            return self.zero
        s, x = v
        x = Leaf(0) if x == ONE else x
        if s > 0:
            return x
        return C.neg_one_tree() if x == Leaf(0) else self.ops.sub(self.zero, x)

    def canon(self, v):
        """Without ``signs`` a negative value is materialised as ``0 - x``."""
        if v is None or self.o.signs or v[0] > 0:
            return v
        return (1, self.node(v))

    def neg(self, v):
        return None if v is None else self.canon((-v[0], v[1]))

    def mul(self, a, b, b_positive=False, a_positive=False):
        if a is None or b is None:
            return None
        (sa, xa), (sb, xb) = a, b
        s = sa * sb
        if xa == ONE:
            return self.canon((s, xb))
        if xb == ONE:
            return self.canon((s, xa))
        if self.o.pos_mul and b_positive:
            return self.canon((s, self.mul_pos(xa, xb)))
        if self.o.pos_mul and a_positive:
            return self.canon((s, self.mul_pos(xb, xa)))
        return self.canon((s, self.ops.mul(self._n(xa), self._n(xb))))

    def _n(self, x):
        return Leaf(0) if x == ONE else x

    def mul_pos(self, x, p):
        """``x * p`` for real ``x`` and ``p > 0``: ``x = e^x - (e^x - x)``, both positive."""
        ex = self.ops.exp(x)
        r = self.ops.sub(ex, x)
        lp = L(p)
        return self.ops.sub(self.ops.exp(self.ops.add(x, lp)),
                            self.ops.exp(self.ops.add(L(r), lp)))

    def add(self, a, b):
        if a is None:
            return b
        if b is None:
            return a
        (sa, xa), (sb, xb) = a, b
        xa, xb = self._n(xa), self._n(xb)
        if sa == sb:
            return self.canon((sa, self.ops.add(xa, xb)))
        if sa > 0:                       # a - |b|
            return (1, self.ops.sub(xa, xb))
        return (1, self.ops.sub(xb, xa))

    def sub(self, a, b):
        return self.add(a, self.neg(b))


class GroupCompiler:
    def __init__(self, n: int, opt: Options = Options()):
        self.n, self.o, self.R = n, opt, RealArith(opt)
        self.gens = gell_mann(n)
        self.params = [T.inp(k) for k in range(len(self.gens))]

    # complex values: None or (re, im) with re/im real values
    def cmul(self, p, q, q_re_positive=False):
        R = self.R
        if p is None or q is None:
            return None
        (a, b), (c, d) = p, q
        if self.o.gauss and None not in (a, b, c, d):
            k1 = R.mul(c, R.add(a, b))
            k2 = R.mul(a, R.sub(d, c))
            k3 = R.mul(b, R.add(c, d))
            return self._c(R.sub(k1, k3), R.add(k1, k2))
        re = R.sub(R.mul(a, c, b_positive=q_re_positive), R.mul(b, d))
        im = R.add(R.mul(a, d), R.mul(b, c, b_positive=q_re_positive))
        return self._c(re, im)

    def _c(self, re, im):
        return None if re is None and im is None else (re, im)

    def cadd(self, p, q):
        if p is None:
            return q
        if q is None:
            return p
        return self._c(self.R.add(p[0], q[0]), self.R.add(p[1], q[1]))

    def identity(self):
        return [[((1, ONE), None) if r == s else None for s in range(self.n)] for r in range(self.n)]

    def factor(self, gen, t):
        """``exp(i t lambda)``; entries ``(re, im)``; positivity flags for cos t."""
        n = self.n
        U = self.identity()
        pos = set()
        _, kind, data = gen
        j, k = data if kind != "D" else (None, None)
        if kind in ("S", "A"):
            cos, sin = (1, LD.cos_z(t)), (1, LD.sin_z(t))
            U[j][j] = U[k][k] = (cos, None)
            pos |= {(j, j), (k, k)}
            if kind == "S":
                U[j][k] = U[k][j] = (None, sin)
            else:
                U[j][k], U[k][j] = (sin, None), (self.R.neg(sin), None)
        else:
            for slot, coeff in self._diag_coeffs(data):
                phi = self._scaled(coeff, t)
                U[slot][slot] = ((1, LD.cos_z(self.R.node(phi))), (1, LD.sin_z(self.R.node(phi))))
        return U, pos

    def _diag_coeffs(self, l):
        """``[(slot, (sign, c-tree))]`` for ``D_l``: ``c = sqrt(2/(l(l+1)))``, last slot ``-l c``."""
        c = Leaf(0) if l == 1 else LD.sqrt_pos(C.div_tree(C.two_nine_tree(), _int(l * (l + 1))))
        out = [(j, (1, ONE if l == 1 else c)) for j in range(l)]
        out.append((l, (-1, ONE if l == 1 else C.mul_tree(_int(l), c))))
        return out

    def _scaled(self, coeff, t):
        s, c = coeff
        return self.R.mul((1, t), (s, c), b_positive=True)

    def merged_diag(self, ts):
        """Product of all diagonal factors: ``diag(exp(i phi_j))``."""
        n = self.n
        phases = [None] * n
        for l, t in zip(range(1, n), ts):
            for slot, coeff in self._diag_coeffs(l):
                phases[slot] = self.R.add(phases[slot], self._scaled(coeff, t))
        U = self.identity()
        for j, phi in enumerate(phases):
            if phi is not None:
                x = self.R.node(phi)
                U[j][j] = ((1, LD.cos_z(x)), (1, LD.sin_z(x)))
        return U, set()

    def matmul(self, A, B, pos):
        n = self.n
        out = [[None] * n for _ in range(n)]
        for i in range(n):
            for j in range(n):
                acc = None
                for k in range(n):
                    acc = self.cadd(acc, self.cmul(A[i][k], B[k][j], q_re_positive=(k, j) in pos))
                out[i][j] = acc
        return out

    def compile(self):
        U = self.identity()
        off = [(g, t) for g, t in zip(self.gens, self.params) if g[1] != "D"]
        diag = [(g, t) for g, t in zip(self.gens, self.params) if g[1] == "D"]
        for g, t in off:
            F, pos = self.factor(g, t)
            U = self.matmul(U, F, pos)
        if self.o.merge_diag and diag:
            F, pos = self.merged_diag([t for _, t in diag])
            U = self.matmul(U, F, pos)
        else:
            for g, t in diag:
                F, pos = self.factor(g, t)
                U = self.matmul(U, F, pos)
        roots, where = [], []
        for i in range(self.n):
            for j in range(self.n):
                if U[i][j] is None:
                    continue
                for part in (0, 1):
                    v = U[i][j][part]
                    if v is not None:
                        roots.append(self.R.node(v))
                        where.append((i, j, part))
        return roots, where
