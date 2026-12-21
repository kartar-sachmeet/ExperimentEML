"""The operator ladder: Python mirrors of the trees in ``lean/EML/Ladder*.lean``.

Every builder here produces exactly the syntax of its Lean definition, so
``experiments/ladder_operators.py`` can bind each tree to its Lean template by
``rfl`` and check it numerically with the branch-exact evaluator.

Rungs (Lean theorem in brackets):

1. ``x + y``, ``x - y`` for every real pair, via the lift constant
   (``add_xy_total``, ``sub_xy_total``); compact versions from ``EML.Compact``.
2. ``-x``, ``x * y``, ``x / y``, ``1/x`` (``EML.Compact``).
3. ``x^y``, ``log_y x``, ``x^(1/y)``, ``|x|`` (``pow_xy``, ``logb_xy``, ``root_xy``, ``abs_x``).
4. ``sin, cos, tan, cot, sec, csc`` on the complex plane off a discrete set
   (``sinZ_spec`` ...; ``sin_real``, ``cos_real``).
5. ``arctan, arcsin, arccos, arsinh`` (``arctan_real`` ...).
6. ``fract x`` and ``floor x`` for every real ``x``, from the branch cut of
   ``Log`` (``fract_real``, ``floor_real``).
7. ``Gamma`` and ``x!`` as the limit of a certified family (``gamma_limit``).
19. The 2-point DFT, the multiplication-free 4-point complex DFT on ``C^4``,
20. and the Gaussian as a fixed point of the Fourier integral
    (``dft_two``, ``dft_four_complex``, ``gauss_fourier_fixed``).
"""
from __future__ import annotations

from functools import lru_cache
from math import factorial

from eml import compact as C
from eml.constants import log_template as L
from eml.tree import EML, Node, one, var

X, Y = var("x"), var("y")


def E(t: Node) -> Node:
    """``exp t = eml(t, 1)``."""
    return EML(t, one())


# ------------------------------------------------------------------ rung 1

@lru_cache(maxsize=1)
def lift() -> Node:
    """``C = e - log(e^e - log(e - e^e))``: ``0 < Im e^C < pi`` (``liftTree``)."""
    e = C.e_tree()
    return EML(one(), EML(e, EML(one(), EML(EML(e, one()), one()))))


def add_total(a: Node, b: Node) -> Node:
    c = lift()
    return EML(c, EML(EML(L(EML(c, E(b))), E(a)), one()))


def sub_total(a: Node, b: Node) -> Node:
    c = lift()
    return EML(L(EML(c, E(b))), E(EML(c, E(a))))


# ------------------------------------------------------------------ rung 3

def pow_tree(a: Node, b: Node) -> Node:
    return E(C.mul_tree(b, L(a)))


def logb_tree(a: Node, b: Node) -> Node:
    return C.div_tree(L(a), L(b))


def root_tree(a: Node, b: Node) -> Node:
    return E(C.div_tree(L(a), b))


def abs_tree(a: Node) -> Node:
    return E(C.div_tree(L(C.square_tree(a)), C.two_nine_tree()))


# ------------------------------------------------------------------ rung 4

def iz(t: Node) -> Node:
    return C.mul_tree(C.i_compact_tree(), t)


def cos_z(t: Node) -> Node:
    return C.cosh_tree(iz(t))


def sin_z(t: Node) -> Node:
    return C.mul_tree(C.neg_i_tree(), C.sinh_tree(iz(t)))


def tan_z(t: Node) -> Node:
    return C.mul_tree(C.neg_i_tree(), C.tanh_tree(iz(t)))


def cot_z(t: Node) -> Node:
    return C.div_tree(cos_z(t), sin_z(t))


def sec_z(t: Node) -> Node:
    return C.reciprocal_tree(cos_z(t))


def csc_z(t: Node) -> Node:
    return C.reciprocal_tree(sin_z(t))


# ------------------------------------------------------------------ rung 5

def neg_i_half() -> Node:
    return C.div_tree(C.neg_i_tree(), C.two_nine_tree())


def sqrt_pos(p: Node) -> Node:
    return E(C.div_tree(L(p), C.two_nine_tree()))


def arctan(t: Node) -> Node:
    return C.mul_tree(neg_i_half(), L(C.div_tree(C.plus_one_tree(iz(t)),
                                                 C.plus_one_tree(C.mul_tree(C.neg_i_tree(), t)))))


def arcsin(t: Node) -> Node:
    return arctan(C.div_tree(t, sqrt_pos(sub_total(one(), C.square_tree(t)))))


def half_pi() -> Node:
    return C.div_tree(C.pi_compact_tree(), C.two_nine_tree())


def arccos(t: Node) -> Node:
    return sub_total(half_pi(), arcsin(t))


def arsinh(t: Node) -> Node:
    return L(add_total(t, sqrt_pos(C.plus_one_tree(C.square_tree(t)))))


# ------------------------------------------------------------------ rung 6

def two_pi_i() -> Node:
    return C.mul_tree(C.neg_nat_tree(2), C.neg_pi_i_tree())


def neg_two_pi_i() -> Node:
    return C.mul_tree(C.two_nine_tree(), C.neg_pi_i_tree())


def d_tree() -> Node:
    return C.reciprocal_tree(neg_two_pi_i())


def m_tree() -> Node:
    return C.mul_tree(C.neg_one_tree(), E(C.mul_tree(neg_two_pi_i(), E(lift()))))


def z_tree(t: Node) -> Node:
    u = E(C.mul_tree(two_pi_i(), EML(lift(), E(t))))
    return C.mul_tree(u, m_tree())


def a_tree() -> Node:
    return L(C.mul_tree(E(C.half_tree()), E(C.mul_tree(C.e_tree(), d_tree()))))


def fract(t: Node) -> Node:
    return EML(L(a_tree()), E(C.mul_tree(d_tree(), EML(one(), z_tree(t)))))


def floor(t: Node) -> Node:
    return sub_total(t, fract(t))


# ------------------------------------------------------------------ rung 7

def prod_tree(t: Node, n: int) -> Node:
    """``t (t+1) ... (t+n)`` (``prodTree``)."""
    p = t
    for k in range(1, n + 1):
        p = C.mul_tree(p, C.plus_nat_tree(t, k))
    return p


def gamma_seq(t: Node, n: int) -> Node:
    """``n^t n! / (t (t+1) ... (t+n))`` (``gammaSeqTree``); tends to ``Gamma(t)``."""
    npow = E(C.mul_tree(t, L(C.nat_tree(n))))
    return C.div_tree(C.mul_tree(npow, C.nat_tree(factorial(n))), prod_tree(t, n))


# ------------------------------------------------------------------ rung 8

def dft4_re0(xr0: Node, xr1: Node, xr2: Node, xr3: Node) -> Node:
    """``Re DFT_4[0] = (xr0 + xr2) + (xr1 + xr3)`` (``dft4Re0Tree``)."""
    return add_total(add_total(xr0, xr2), add_total(xr1, xr3))


def dft4_im0(xi0: Node, xi1: Node, xi2: Node, xi3: Node) -> Node:
    """``Im DFT_4[0] = (xi0 + xi2) + (xi1 + xi3)`` (``dft4Im0Tree``)."""
    return add_total(add_total(xi0, xi2), add_total(xi1, xi3))


def dft4_re1(xr0: Node, xr2: Node, xi1: Node, xi3: Node) -> Node:
    """``Re DFT_4[1] = (xr0 - xr2) + (xi1 - xi3)`` (``dft4Re1Tree``)."""
    return add_total(sub_total(xr0, xr2), sub_total(xi1, xi3))


def dft4_im1(xr1: Node, xr3: Node, xi0: Node, xi2: Node) -> Node:
    """``Im DFT_4[1] = (xi0 - xi2) - (xr1 - xr3)`` (``dft4Im1Tree``)."""
    return sub_total(sub_total(xi0, xi2), sub_total(xr1, xr3))


def dft4_re2(xr0: Node, xr1: Node, xr2: Node, xr3: Node) -> Node:
    """``Re DFT_4[2] = (xr0 + xr2) - (xr1 + xr3)`` (``dft4Re2Tree``)."""
    return sub_total(add_total(xr0, xr2), add_total(xr1, xr3))


def dft4_im2(xi0: Node, xi1: Node, xi2: Node, xi3: Node) -> Node:
    """``Im DFT_4[2] = (xi0 + xi2) - (xi1 + xi3)`` (``dft4Im2Tree``)."""
    return sub_total(add_total(xi0, xi2), add_total(xi1, xi3))


def dft4_re3(xr0: Node, xr2: Node, xi1: Node, xi3: Node) -> Node:
    """``Re DFT_4[3] = (xr0 - xr2) - (xi1 - xi3)`` (``dft4Re3Tree``)."""
    return sub_total(sub_total(xr0, xr2), sub_total(xi1, xi3))


def dft4_im3(xr1: Node, xr3: Node, xi0: Node, xi2: Node) -> Node:
    """``Im DFT_4[3] = (xi0 - xi2) + (xr1 - xr3)`` (``dft4Im3Tree``)."""
    return add_total(sub_total(xi0, xi2), sub_total(xr1, xr3))


def gauss() -> Node:
    """``exp(-pi x^2) = 1/exp(pi x^2)``: its own Fourier transform (``gauss_fourier_fixed``)."""
    return C.exp_neg_tree(C.mul_tree(C.pi_compact_tree(), C.square_tree(X)))


# ------------------------------------------------------------------ Γ as a recurrent circuit

Z = var("z")


def gamma_step() -> Node:
    """``P · ((n+1)/n)^s / (1 + s/(n+1))`` in ``(s, n, P) = (x, y, z)``
    (``gammaStepTree``): iterating it from ``P_1 = 1/(s(s+1))`` gives the
    Euler product, which converges to ``Gamma(s)`` (``gamma_recurrent``)."""
    ratio = C.div_tree(C.plus_one_tree(Y), Y)
    return C.div_tree(C.mul_tree(Z, E(C.mul_tree(X, L(ratio)))),
                      C.plus_one_tree(C.div_tree(X, C.plus_one_tree(Y))))
