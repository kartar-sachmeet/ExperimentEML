"""Exact Pure-EML Circuits for Physics (1D Heat Transfer Equation!), Complex-i Trig/Euler,
and Transformer Neural Network Blocks — Built Strictly From Lean-Certified EML Primitives.

Every function returns a genuine `eml.tree.Node` using ONLY binary `EML(a, b) = exp(a) - Log(b)`
and leaves `{1, x, y}` (with `i` and `pi` expanded via our Lean-4-certified `EML.Compact` trees!),
then verified numerically + symbolically + via `check_heat_equation_pde` & `decompile_circuit`!
"""
from __future__ import annotations

from eml import compact as C
from eml.dag_macros import build_m_exp, build_m_log1
from eml.tree import EML, Leaf, Node

ONE = Leaf(0)
X = Leaf(1)
Y = Leaf(2)


# ------------------------------------------------------------------ 1. 1D Heat Transfer Equation Kernel!


def heat_gaussian_core_tree(x: Node = X, t: Node = Y) -> Node:
    """Exact pure-EML tree for the 1D Heat Gaussian core ``exp(-x^2 / (4*t))``."""
    x2 = C.square_tree(x)
    four_t = C.mul_tree(C.nat_tree(4), t)
    ratio = C.div_tree(x2, four_t)
    return C.exp_neg_tree(ratio)


def heat_kernel_1d_tree(x: Node = X, t: Node = Y) -> Node:
    """Exact pure-EML tree for the **1D Heat Transfer Equation Fundamental Solution**:

        ``G(x, t) = (1 / sqrt(4 * pi * t)) * exp(-x^2 / (4 * t))``

    Satisfies the exact 1D Heat Transfer PDE ``dG/dt = 1.0 * d^2G/dx^2``!
    Uses our Lean-4-certified 48-gate ``pi_compact_tree()`` and certified ``sqrt_tree``!
    """
    four_pi_t = C.mul_tree(C.mul_tree(C.nat_tree(4), C.pi_compact_tree()), t)
    denom = C.sqrt_tree(four_pi_t)
    core = heat_gaussian_core_tree(x, t)
    return C.div_tree(core, denom)


# ------------------------------------------------------------------ 2. Complex-i Euler & Trigonometric Circuits!


def euler_exp_ix_tree(x: Node = X) -> Node:
    """Exact pure-EML tree for Euler's U(1) rotation ``exp(i * x)`` using certified 33-gate ``i_compact_tree``."""
    ix = C.mul_tree(C.i_compact_tree(), x)
    return build_m_exp(ix)


def cos_eml_tree(x: Node = X) -> Node:
    """Exact pure-EML tree for ``cos(x) = (exp(i*x) + exp(-i*x)) / 2``."""
    ix = C.mul_tree(C.i_compact_tree(), x)
    e_pos = build_m_exp(ix)
    e_neg = C.exp_neg_tree(ix)
    return C.div_tree(C.add_global_tree(e_pos, e_neg), C.two_tree())


def sin_eml_tree(x: Node = X) -> Node:
    """Exact pure-EML tree for ``sin(x) = (exp(i*x) - exp(-i*x)) / (2*i)``."""
    ix = C.mul_tree(C.i_compact_tree(), x)
    e_pos = build_m_exp(ix)
    e_neg = C.exp_neg_tree(ix)
    two_i = C.mul_tree(C.two_tree(), C.i_compact_tree())
    return C.div_tree(C.subtract_tree(e_pos, e_neg), two_i)


def pythagorean_trig_lhs_tree(x: Node = X) -> Node:
    """Exact pure-EML tree for ``cos^2(x) + sin^2(x)`` (equals ``1`` globally!)."""
    return C.add_global_tree(C.square_tree(cos_eml_tree(x)), C.square_tree(sin_eml_tree(x)))


def hyperbolic_identity_lhs_tree(x: Node = X) -> Node:
    """Exact pure-EML tree for ``cosh^2(x) - sinh^2(x)`` (equals ``1`` globally!)."""
    return C.subtract_tree(C.square_tree(C.cosh_tree(x)), C.square_tree(C.sinh_tree(x)))


# ------------------------------------------------------------------ 3. Transformer Neural Network Circuits in EML!


def sigmoid_eml_tree(x: Node = X) -> Node:
    """Exact pure-EML tree for logistic sigmoid ``sigma(x) = 1 / (1 + exp(-x))``."""
    return C.reciprocal_tree(C.plus_one_tree(C.exp_neg_tree(x)))


def softplus_eml_tree(x: Node = X) -> Node:
    """Exact pure-EML tree for ``softplus(x) = ln(1 + exp(x))`` (smooth ReLU)."""
    return build_m_log1(C.plus_one_tree(build_m_exp(x)))


def silu_eml_tree(x: Node = X) -> Node:
    """Exact pure-EML tree for ``SiLU(x) = Swish(x) = x * sigmoid(x)`` (Llama / modern Transformer FFN)."""
    return C.mul_tree(x, sigmoid_eml_tree(x))


def logsumexp_eml_tree(x: Node = X, y: Node = Y) -> Node:
    """Exact pure-EML tree for ``LogSumExp(x, y) = ln(exp(x) + exp(y))``."""
    return build_m_log1(C.add_global_tree(build_m_exp(x), build_m_exp(y)))


def softmax_weight_eml_tree(x: Node = X, y: Node = Y) -> Node:
    """Exact pure-EML tree for 2-token attention weight ``Softmax_1(x, y) = exp(x) / (exp(x) + exp(y))``."""
    ex = build_m_exp(x)
    ey = build_m_exp(y)
    return C.div_tree(ex, C.add_global_tree(ex, ey))


def transformer_block_eml_outputs(x: Node = X, y: Node = Y) -> tuple[list[Node], list[str]]:
    """Multi-output EML Transformer circuit: `(Softmax_1(x,y), LogSumExp(x,y), SiLU(x), tanh(x))`."""
    return (
        [softmax_weight_eml_tree(x, y), logsumexp_eml_tree(x, y), silu_eml_tree(x), C.tanh_tree(x)],
        ["attn_softmax_w0", "attn_logsumexp", "ffn_silu", "gate_tanh"],
    )
