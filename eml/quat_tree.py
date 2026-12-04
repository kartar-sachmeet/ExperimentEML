"""Quaternions integrated via mirrored tree iteration (Cayley-Dickson / SU(2) spinors).

Plain ``eml(a, b) = exp(a) - Log(b)`` values live in ``C``, where only ``+-i``
square to ``-1`` and multiplication commutes.  However, an EML node naturally
pairs two branches ``(u, v)``.  When EML trees act as endomorphisms on a
two-branch complex pair ``(u, v) in C^2`` (composed by substitution ``@``):

* ``I(u, v) = (i*u, -i*v)`` applies the certified EML imaginary unit ``i`` and
  its branch-conjugate ``-i`` across the two branches;
* ``J(u, v) = (v, -u)`` **mirrors** (swaps) the two branches with a sign flip.

Iterating ``I`` and ``J`` in opposite (mirrored) orders yields ``+k`` and ``-k``:

    (I @ J)(u, v) = I(v, -u) = (i*v,  i*u) = +K(u, v)
    (J @ I)(u, v) = J(iu,-iv)= (-i*v,-i*u) = -K(u, v)

with ``I^2 = J^2 = K^2 = I @ J @ K = -Id``.  General quaternions
``q = q0 + q1*i + q2*j + q3*k`` are tree pairs ``M(q)(u, v)`` whose product IS
tree iteration ``@`` (``M(p) @ M(q) = M(p*q)``) and whose integer powers ``q^n``
use the geometric squaring step ``G(Q) = Q @ Q`` in ``O(log n)`` iterations.

Two layers are provided:
1. ``PairTree``: pure EML trees ``(left: Node, right: Node)`` over complex
   variables ``(u, v) = (Leaf(1), Leaf(2))``, verified by ``exact_eval`` and
   composed directly by ``substitute_tree``.
2. ``QuatSpinor``: symbolic ``CExpr`` (total-real backed, zero-safe) 2x2
   Cayley-Dickson spinor operator over ``eml.clifford.CExpr``, supporting
   arbitrary zero components, ``@`` composition, geometric powers ``q^n``,
   3D rotations ``q @ v @ q^{-1}``, and ``exp``/``log`` via EML circuits.
"""
from __future__ import annotations

from dataclasses import dataclass

from eml import clifford as CL, compact as C, operators as O
from eml.circuit import Circuit
from eml.exact_eval import evaluate_branches
from eml.geom_step import iter_square
from eml.tree import Leaf, Node

U_LEAF = Leaf(1)   # x
V_LEAF = Leaf(2)   # y


# ------------------------------------------------------------------ 1. Pure EML PairTree

@dataclass(frozen=True)
class PairTree:
    """An endomorphism ``(u, v) -> (left(u, v), right(u, v))`` of two EML trees."""
    left: Node
    right: Node

    def __matmul__(self, other: "PairTree") -> "PairTree":
        """Tree iteration / apply: ``(F @ G)(u, v) = F(G.left(u, v), G.right(u, v))``."""
        sigma = {U_LEAF.id: other.left, V_LEAF.id: other.right}
        return PairTree(O.substitute_tree(self.left, sigma), O.substitute_tree(self.right, sigma))

    def geom_pow(self, n: int) -> "PairTree":
        """Geometric squaring ``F -> F @ F`` in ``O(log n)`` tree iterations."""
        if n < 1:
            raise ValueError("n must be >= 1 for PairTree.geom_pow")
        return iter_square(self, n, lambda a, b: a @ b)

    def eval_branches(self, u: complex, v: complex) -> tuple[list[complex], list[complex]]:
        """Branch-exact evaluation of both branches at complex ``(u, v)``."""
        env = {"x": u, "y": v}
        return evaluate_branches(self.left, env), evaluate_branches(self.right, env)

    def gates(self) -> int:
        c = Circuit()
        r1 = c.from_tree(self.left)
        r2 = c.from_tree(self.right)
        return sum(1 for i in c.reachable(r1, r2) if c.left[i] >= 0)


def pure_id_pair() -> PairTree:
    return PairTree(U_LEAF, V_LEAF)


def pure_neg_id_pair() -> PairTree:
    return PairTree(C.neg_global_tree(U_LEAF), C.neg_global_tree(V_LEAF))


def pure_i_pair() -> PairTree:
    """``I(u, v) = (i*u, -i*v)`` using the Lean-certified ``i`` and ``-i`` trees."""
    return PairTree(C.mul_tree(C.i_compact_tree(), U_LEAF), C.mul_tree(C.neg_i_tree(), V_LEAF))


def pure_j_mirror() -> PairTree:
    """``J(u, v) = (v, -u)``: mirrors the two tree branches with a sign flip."""
    return PairTree(V_LEAF, C.neg_global_tree(U_LEAF))


def pure_k_pair() -> PairTree:
    """``K = I @ J`` via mirrored tree iteration."""
    return pure_i_pair() @ pure_j_mirror()


def pure_neg_k_pair() -> PairTree:
    """``-K = J @ I`` via reversed-order tree iteration."""
    return pure_j_mirror() @ pure_i_pair()


# ------------------------------------------------------------------ 2. Symbolic CExpr / total-real QuatSpinor

@dataclass(frozen=True)
class QuatSpinor:
    """Quaternion ``q = q0 + q1*i + q2*j + q3*k`` as a 2x2 spinor tree map:

        (u, v) -> (a*u + b*v, -conj(b)*u + conj(a)*v)

    where ``a = q0 + i*q1`` and ``b = q2 + i*q3`` (``CExpr`` over total-real ``O.Expr``).
    Because ``QuatSpinor`` is closed under substitution ``@``, quaternion products
    and geometric powers ``q^n`` require only tree iteration.
    """
    a: CL.CExpr
    b: CL.CExpr
    c: CL.CExpr  # -conj(b)
    d: CL.CExpr  # conj(a)

    @classmethod
    def from_components(cls, q0=0, q1=0, q2=0, q3=0) -> "QuatSpinor":
        e0, e1, e2, e3 = (O.lift(v) for v in (q0, q1, q2, q3))
        a = CL.CExpr(e0, e1)
        b = CL.CExpr(e2, e3)
        c = CL.CExpr(-e2, e3)   # -(q2 - i*q3) = -q2 + i*q3
        d = CL.CExpr(e0, -e1)   # q0 - i*q1
        return cls(a, b, c, d)

    @classmethod
    def vars(cls, prefix: str = "q") -> "QuatSpinor":
        return cls.from_components(*(O.var(f"{prefix}{k}") for k in range(4)))

    def apply_pair(self, u: CL.CExpr, v: CL.CExpr) -> tuple[CL.CExpr, CL.CExpr]:
        return (self.a * u + self.b * v, self.c * u + self.d * v)

    def __matmul__(self, other: "QuatSpinor") -> "QuatSpinor":
        """Tree iteration / composition ``(P @ Q)(u, v) = P(Q(u, v))``."""
        return QuatSpinor(
            self.a * other.a + self.b * other.c,
            self.a * other.b + self.b * other.d,
            self.c * other.a + self.d * other.c,
            self.c * other.b + self.d * other.d,
        )

    def __add__(self, other: "QuatSpinor") -> "QuatSpinor":
        return QuatSpinor(self.a + other.a, self.b + other.b, self.c + other.c, self.d + other.d)

    def __sub__(self, other: "QuatSpinor") -> "QuatSpinor":
        return QuatSpinor(self.a - other.a, self.b - other.b, self.c - other.c, self.d - other.d)

    def __neg__(self) -> "QuatSpinor":
        return QuatSpinor(-self.a, -self.b, -self.c, -self.d)

    def scale(self, s) -> "QuatSpinor":
        se = CL.CExpr.lift(s)
        return QuatSpinor(self.a * se, self.b * se, self.c * se, self.d * se)

    def conj(self) -> "QuatSpinor":
        """Quaternion conjugate (spinor Hermitian adjoint)."""
        return QuatSpinor(self.d, -self.b, -self.c, self.a)

    def norm_sq(self) -> O.Expr:
        return self.a.norm_sq() + self.b.norm_sq()

    def inv(self) -> "QuatSpinor":
        n2 = self.norm_sq()
        return self.conj().scale(O.ONE / n2)

    def rotate(self, p: "QuatSpinor") -> "QuatSpinor":
        """3D rotation ``q @ p @ q^{-1}`` via tree iteration."""
        return self @ p @ self.inv()

    def geom_pow(self, n: int) -> "QuatSpinor":
        """``q^n`` in ``O(log |n|)`` geometric squaring iterations ``Q -> Q @ Q``."""
        if n < 0:
            return self.inv().geom_pow(-n)
        return iter_square(self, n, lambda a, b: a @ b, identity=SPINOR_ONE)

    def components(self) -> tuple[O.Expr, O.Expr, O.Expr, O.Expr]:
        """Read back ``(q0, q1, q2, q3)`` from applying to the unit pair ``(1, 0)``."""
        col0_u, _ = self.apply_pair(CL.C_ONE, CL.C_ZERO)
        return (col0_u.re, col0_u.im, self.b.re, self.b.im)

    def evaluate(self, values: dict, prec: int = 256):
        """Compile ``(q0, q1, q2, q3)`` to one shared total-real EML circuit in Arb."""
        balls, cp, _ = O.evaluate(list(self.components()), values, prec=prec)
        return balls, cp


SPINOR_ONE = QuatSpinor.from_components(1, 0, 0, 0)
SPINOR_I = QuatSpinor.from_components(0, 1, 0, 0)
SPINOR_J = QuatSpinor.from_components(0, 0, 1, 0)
SPINOR_K = SPINOR_I @ SPINOR_J
SPINOR_NEG_K = SPINOR_J @ SPINOR_I


def spinor_exp_trees(q_nodes: tuple[Node, Node, Node, Node]) -> tuple[list[Node], int]:
    """Compile ``exp(q)`` as a 4-component EML circuit (reusing ``math_map.quat_exp_trees``)."""
    from eml.math_map import quat_exp_trees
    return quat_exp_trees(q_nodes)


def spinor_log_trees(q_nodes: tuple[Node, Node, Node, Node]) -> tuple[list[Node], int]:
    """Compile ``log(q)`` as a 4-component EML circuit (reusing ``math_map.quat_log_trees``)."""
    from eml.math_map import quat_log_trees
    return quat_log_trees(q_nodes)
