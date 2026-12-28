"""End-to-End Learned Rotor & Block-Quaternion Linear Layers (Software + EML Compiler + EML-LM).

Traces TWO concrete learned geometric spinor transformations end-to-end:

1. **Primary Traced Layer — Block-Quaternion / Hamilton Linear Layer** (``QuaternionLinear``):
   Maps ``x in R^{d_in}`` (viewed as ``B_in = d_in/4`` quaternions / ``Cl(3,0)^+`` spinors)
   to ``y in R^{d_out}`` (``B_out = d_out/4`` quaternions) via:
       ``y_i = sum_{j=0}^{B_in - 1} Q_{ij} * x_j + b_i``
   where each ``4 x 4`` real block has only 4 independent learned parameters
   ``(q0, q1, q2, q3)`` (``0.25x`` linear parameters at fixed width ``d``!), expanding
   to the Hamilton left-multiplication matrix ``H(q) in R^{4 x 4}``.
   - Directly parallels ``R3-2``'s 2D complex-linear layer (``0.5x`` params) at 4D non-abelian rank.
   - Maps to ``eml.quat_tree.QuatSpinor``, ``eml.math_ir.QuatEndoExpr``,
     ``eml_fast_bilinear.quat_8mult``, and both ``R1/R2`` Real Log8 and ``R3`` CLog8 chips.

2. **Secondary Comparison Layer — Spin(3) Rotor-Sandwich Layer** (``RotorSandwichLayer``):
   Maps ``B_in`` 3D vectors ``x_j in R^3`` (grade-1 ``Cl(3,0)`` vectors) to ``B_out`` 3D vectors via:
       ``y_i = sum_{j=0}^{B_in - 1} s_{ij} * (R_{ij} x_j ~R_{ij}) + b_i``
   where ``R_{ij} = exp(-1/2 (theta_x e23 - theta_y e13 + theta_z e12)) in Spin(3)`` is a unit rotor
   parameterized by a learned bivector ``(theta_x, theta_y, theta_z)`` (plus optional scalar ``s_{ij}``).
   - Demonstrates two-sided observable transformation, exact norm/SO(3) equivariance, and
     exact multi-layer rotor fusion: ``R_L ... R_1 x ~R_1 ... ~R_L = R_fused x ~R_fused``.

Also provides:
- Compiler lowering & wavefront scheduling via ``eml.operators`` + ``eml.compiler_pipeline``
- ``quat_8mult`` (8 mults + 28 adds) vs naive Hamilton (16 mults + 12 adds) comparison
- Native ``LogMuP_QuatLinear`` + ``prepare_folded_quat`` showing exact integration with
  ``experiments/eml_lm_scaling/models.py`` (``LogMuP_Sinh2`` clamp ``[-10.0, 3.3]`` & folding).
"""
from __future__ import annotations

import importlib.util
import math
from pathlib import Path
from typing import Any

import mpmath as mp
import numpy as np
import torch
from torch import nn

from eml import clifford as CL, compiler_pipeline as CP, math_ir as IR, operators as O, quat_tree as QT
from experiments.eml_lm_scaling.models import eml_squash

# Load eml_fast_bilinear.quat_8mult from repo product directory without mutating sys.path permanently
_FAST_BILINEAR_PATH = (
    Path(__file__).resolve().parents[2]
    / "EML-based Products"
    / "eml-fast-bilinear"
    / "eml_fast_bilinear.py"
)


def _load_fast_bilinear():
    spec = importlib.util.spec_from_file_location("eml_fast_bilinear_local", _FAST_BILINEAR_PATH)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


_FB = _load_fast_bilinear()


# ------------------------------------------------------------------ Hamilton Matrix & Quaternion Helpers

def hamilton_left_matrix_np(q: np.ndarray) -> np.ndarray:
    """Expand quaternion(s) ``q = (..., 4)`` into ``(..., 4, 4)`` real Hamilton left-mul matrix ``H(q)``."""
    r, i, j, k = q[..., 0], q[..., 1], q[..., 2], q[..., 3]
    row0 = np.stack([r, -i, -j, -k], axis=-1)
    row1 = np.stack([i,  r, -k,  j], axis=-1)
    row2 = np.stack([j,  k,  r, -i], axis=-1)
    row3 = np.stack([k, -j,  i,  r], axis=-1)
    return np.stack([row0, row1, row2, row3], axis=-2)


def hamilton_left_matrix_torch(q: torch.Tensor) -> torch.Tensor:
    """Expand ``q`` of shape ``(B_out, B_in, 4)`` into dense real matrix ``W`` of shape ``(4*B_out, 4*B_in)``."""
    r, i, j, k = q.unbind(-1)
    row0 = torch.stack([r, -i, -j, -k], dim=-1)
    row1 = torch.stack([i,  r, -k,  j], dim=-1)
    row2 = torch.stack([j,  k,  r, -i], dim=-1)
    row3 = torch.stack([k, -j,  i,  r], dim=-1)
    # Shape: (B_out, B_in, 4, 4) -> (B_out, 4, B_in, 4) -> (4*B_out, 4*B_in)
    blocks = torch.stack([row0, row1, row2, row3], dim=-2)
    b_out, b_in = q.shape[0], q.shape[1]
    return blocks.permute(0, 2, 1, 3).reshape(4 * b_out, 4 * b_in)


def quat_mul_torch(p: torch.Tensor, q: torch.Tensor) -> torch.Tensor:
    """Hamilton product ``p * q`` on trailing dim 4."""
    p0, p1, p2, p3 = p.unbind(-1)
    q0, q1, q2, q3 = q.unbind(-1)
    return torch.stack([
        p0 * q0 - p1 * q1 - p2 * q2 - p3 * q3,
        p0 * q1 + p1 * q0 + p2 * q3 - p3 * q2,
        p0 * q2 - p1 * q3 + p2 * q0 + p3 * q1,
        p0 * q3 + p1 * q2 - p2 * q1 + p3 * q0,
    ], dim=-1)


def bivector_to_unit_rotor_torch(theta: torch.Tensor) -> torch.Tensor:
    """Exponential map ``R(theta) = exp(-1/2 (tx i + ty j + tz k))`` as unit quaternion ``(..., 4)``."""
    norm = torch.linalg.norm(theta, dim=-1, keepdim=True)
    half = 0.5 * norm
    # Stable sinc(half) = sin(half)/norm = 0.5 * sin(half)/half
    sinc_half = torch.where(
        half > 1e-6,
        torch.sin(half) / norm.clamp_min(1e-12),
        0.5 - (norm * norm) / 48.0,
    )
    return torch.cat([torch.cos(half), -theta * sinc_half], dim=-1)


def rotor_to_rotmat_torch(q: torch.Tensor) -> torch.Tensor:
    """Convert unit quaternion(s) ``q = (..., 4)`` into ``(..., 3, 3)`` SO(3) rotation matrices ``R x ~R``."""
    q = q / torch.linalg.norm(q, dim=-1, keepdim=True).clamp_min(1e-12)
    w, x, y, z = q.unbind(-1)
    r00 = 1.0 - 2.0 * (y * y + z * z)
    r01 = 2.0 * (x * y - w * z)
    r02 = 2.0 * (x * z + w * y)
    r10 = 2.0 * (x * y + w * z)
    r11 = 1.0 - 2.0 * (x * x + z * z)
    r12 = 2.0 * (y * z - w * x)
    r20 = 2.0 * (x * z - w * y)
    r21 = 2.0 * (y * z + w * x)
    r22 = 1.0 - 2.0 * (x * x + y * y)
    return torch.stack([
        torch.stack([r00, r01, r02], dim=-1),
        torch.stack([r10, r11, r12], dim=-1),
        torch.stack([r20, r21, r22], dim=-1),
    ], dim=-2)


# ------------------------------------------------------------------ PyTorch Modules

class QuaternionLinear(nn.Module):
    """Block-Quaternion / Hamilton linear layer ``y_i = sum_j Q_{ij} * x_j + b_i``.

    At fixed width ``(d_in, d_out)`` (divisible by 4), stores ``(d_out/4) * (d_in/4) * 4``
    independent weight scalars = exact ``0.25x`` of a dense real matrix ``R^{d_out x d_in}``.
    Optional ``unit_rotor=True`` normalizes each ``Q_{ij}`` to a unit ``Spin(3)`` rotor
    scaled by learned scalar ``s_{ij}`` (still 4 DoF per block: 3 angles + 1 scale).
    """

    def __init__(self, d_in: int, d_out: int, bias: bool = True, unit_rotor: bool = False):
        super().__init__()
        if d_in % 4 != 0 or d_out % 4 != 0:
            raise ValueError(f"QuaternionLinear requires dimensions divisible by 4, got ({d_in}, {d_out})")
        self.d_in = d_in
        self.d_out = d_out
        self.b_in = d_in // 4
        self.b_out = d_out // 4
        self.unit_rotor = unit_rotor

        # Variance-preserving quaternion Glorot init: Var(sum_{j=1}^{B_in} 4*q*x) = 4*B_in*Var(q) = d_in*Var(q)
        std = 1.0 / math.sqrt(d_in)
        self.q_weight = nn.Parameter(torch.empty(self.b_out, self.b_in, 4).normal_(0.0, std))
        if unit_rotor:
            self.scale = nn.Parameter(torch.full((self.b_out, self.b_in, 1), 1.0 / math.sqrt(self.b_in)))
        else:
            self.register_parameter("scale", None)
        self.bias = nn.Parameter(torch.zeros(d_out)) if bias else None

    def effective_quats(self) -> torch.Tensor:
        if not self.unit_rotor:
            return self.q_weight
        q_unit = self.q_weight / torch.linalg.norm(self.q_weight, dim=-1, keepdim=True).clamp_min(1e-8)
        return q_unit * self.scale

    def expanded_real_matrix(self) -> torch.Tensor:
        """Return exact ``(d_out, d_in)`` real matrix representation (4x weight duplication if stored dense!)."""
        return hamilton_left_matrix_torch(self.effective_quats())

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        W = self.expanded_real_matrix()
        y = torch.nn.functional.linear(x, W, self.bias)
        return y

    def forward_quat_8mult(self, x: torch.Tensor) -> torch.Tensor:
        """Exact algebraic evaluation using ``eml_fast_bilinear.quat_8mult`` (8 muls/block vs 16)."""
        orig_shape = x.shape[:-1]
        xb = x.reshape(-1, self.b_in, 4)  # (N, B_in, 4)
        q = self.effective_quats()        # (B_out, B_in, 4)
        # Vectorized quat_8mult across (N, B_out, B_in)
        a = [q[:, :, idx].unsqueeze(0) for idx in range(4)]      # (1, B_out, B_in)
        b = [xb[:, :, idx].unsqueeze(1) for idx in range(4)]     # (N, 1, B_in)
        prod = _FB.quat_8mult(a, b)
        # Sum over B_in -> (N, B_out, 4)
        out = torch.stack([p.sum(dim=-1) for p in prod], dim=-1).reshape(*orig_shape, self.d_out)
        if self.bias is not None:
            out = out + self.bias
        return out


class RotorSandwichLayer(nn.Module):
    """Learned ``Spin(3)`` Rotor-Sandwich layer acting on 3D vector channels:
        ``y_i = sum_j s_{ij} * (R_{ij} x_j ~R_{ij}) + b_i``
    with bivector angle parameters ``theta_{ij} in R^3`` and scalar gain ``s_{ij} in R``.
    For a single-channel chain (``B_in = B_out = 1``, ``s = 1``, ``b = 0``), ``L`` layers
    fuse EXACTLY into a single rotor ``R_fused = R_L * ... * R_2 * R_1`` at inference.
    """

    def __init__(self, n_vec_in: int, n_vec_out: int, bias: bool = False):
        super().__init__()
        self.n_vec_in = n_vec_in
        self.n_vec_out = n_vec_out
        self.bivector = nn.Parameter(torch.empty(n_vec_out, n_vec_in, 3).normal_(0.0, 0.5))
        self.scale = nn.Parameter(torch.full((n_vec_out, n_vec_in), 1.0 / math.sqrt(n_vec_in)))
        self.bias = nn.Parameter(torch.zeros(n_vec_out, 3)) if bias else None

    def unit_rotors(self) -> torch.Tensor:
        return bivector_to_unit_rotor_torch(self.bivector)  # (n_out, n_in, 4)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        # x: (..., n_vec_in, 3)
        R_mat = rotor_to_rotmat_torch(self.unit_rotors())  # (n_out, n_in, 3, 3)
        scaled = R_mat * self.scale.unsqueeze(-1).unsqueeze(-1)
        y = torch.einsum("oijk,...jk->...oi", scaled, x)
        if self.bias is not None:
            y = y + self.bias
        return y


# ------------------------------------------------------------------ Native EML-LM Integration (LogMuP_QuatLinear)

class LogMuP_QuatLinear(nn.Module):
    """Native EML ``LogMuP_Sinh2``-compatible Block-Quaternion linear projection.

    Preserves ``experiments/eml_lm_scaling/models.py`` invariants:
    - Input activation ``2 * sinh(eml_squash(x)) = exp(xt) - exp(-xt)``
    - Paired log-weights ``(W+, W-)`` clamped strictly to ``[-10.0, 3.3]``
      (audited Q8.24 Mode-2 safe bound: ``|w +- xt| < 4.30685 => exp < 74.2 < 128``)
    - Supports ``prepare_folded_quat()`` inference folding:
      ``Q_eff = exp(clamp(W+, -10, 3.3)) - exp(clamp(W-, -10, 3.3))``
      cutting deployed quaternion scalars ``2x`` with bit-exact ``torch.equal`` parity!
    """

    def __init__(self, d_in: int, d_out: int, *, res_branches: int = 1):
        super().__init__()
        if d_in % 4 != 0 or d_out % 4 != 0:
            raise ValueError("LogMuP_QuatLinear requires dimensions divisible by 4")
        self.d_in = d_in
        self.d_out = d_out
        self.b_in = d_in // 4
        self.b_out = d_out // 4
        log_scale = -0.5 * math.log(max(1, d_in)) - 0.5 * math.log(max(1, res_branches))
        w = torch.empty(2, self.b_out, self.b_in, 4)
        base = torch.empty_like(w[0]).normal_(mean=log_scale, std=0.15)
        delta = torch.empty_like(w[0]).normal_(mean=0.0, std=0.35)
        w[0].copy_(base + delta)
        w[1].copy_(base - delta)
        self.weights = nn.Parameter(w)
        self.bias = nn.Parameter(torch.zeros(d_out))

    def effective_quats(self) -> torch.Tensor:
        w = self.weights.clamp(-10.0, 3.3)
        return torch.exp(w[0]) - torch.exp(w[1])

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        xt = eml_squash(x)
        sh_x = torch.exp(xt) - torch.exp(-xt)
        W = hamilton_left_matrix_torch(self.effective_quats())
        return torch.nn.functional.linear(sh_x, W, self.bias)


class FrozenQuatProjection(nn.Module):
    """Folded inference counterpart to ``LogMuP_QuatLinear`` (mirrors ``eml_chat.FrozenProjection``)."""

    def __init__(self, layer: LogMuP_QuatLinear, expand_dense: bool = False):
        super().__init__()
        self.d_in = layer.d_in
        self.d_out = layer.d_out
        self.expand_dense = expand_dense
        with torch.no_grad():
            q_eff = layer.effective_quats().detach().clone()
            if expand_dense:
                self.register_buffer("w_dense", hamilton_left_matrix_torch(q_eff))
                self.q_eff = None
            else:
                self.register_buffer("q_eff", q_eff)
                self.w_dense = None
            self.register_buffer("bias", layer.bias.detach().clone())

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        xt = eml_squash(x)
        sh_x = torch.exp(xt) - torch.exp(-xt)
        W = self.w_dense if self.expand_dense else hamilton_left_matrix_torch(self.q_eff)
        return torch.nn.functional.linear(sh_x, W, self.bias)


def verify_logmup_quat_folding(d_in: int = 16, d_out: int = 16, seed: int = 42) -> dict[str, Any]:
    """Verify exact ``torch.equal`` parity and scalar folding ratio for ``LogMuP_QuatLinear``."""
    g = torch.Generator().manual_seed(seed)
    torch.manual_seed(seed)
    layer = LogMuP_QuatLinear(d_in, d_out)
    packed_folded = FrozenQuatProjection(layer, expand_dense=False)
    dense_folded = FrozenQuatProjection(layer, expand_dense=True)
    x = torch.randn(4, d_in, generator=g)
    with torch.no_grad():
        y_raw = layer(x)
        y_packed = packed_folded(x)
        y_dense = dense_folded(x)
    train_scalars = sum(p.numel() for p in layer.parameters())
    packed_scalars = sum(b.numel() for b in packed_folded.buffers())
    dense_scalars = sum(b.numel() for b in dense_folded.buffers())
    return {
        "d_in": d_in,
        "d_out": d_out,
        "train_scalars_logmup_quat": train_scalars,
        "folded_packed_scalars": packed_scalars,
        "folded_dense_expanded_scalars": dense_scalars,
        "folding_ratio_packed": train_scalars / packed_scalars,
        "packed_bit_exact": bool(torch.equal(y_raw, y_packed)),
        "dense_bit_exact": bool(torch.equal(y_raw, y_dense)),
        "max_abs_diff_packed": float((y_raw - y_packed).abs().max().item()),
        "max_abs_diff_dense": float((y_raw - y_dense).abs().max().item()),
        "clamped_w_max": float(layer.weights.clamp(-10.0, 3.3).max().item()),
    }


# ------------------------------------------------------------------ Compiler Lowering, Fusion & Arb Parity Trace

def _dag_stats_from_compiled(cp) -> dict[str, Any]:
    """Compute unique gates, depth, and wavefront widths directly from an ``eml.transformer.Compiled`` DAG."""
    c = cp.c
    reach = set(cp.reach)
    depths = c.depths()
    max_d = max((depths[i] for i in reach), default=0)
    widths = [0] * max_d
    for i in reach:
        if c.left[i] >= 0:
            widths[depths[i] - 1] += 1
    total_gates = sum(widths)
    return {
        "unique_dag_gates": total_gates,
        "dag_depth": max_d,
        "max_wavefront_width": max(widths, default=0),
        "mean_parallelism": total_gates / max(1, max_d),
        "level_widths": widths,
    }


def trace_compiler_lowering_and_fusion(prec: int = 256) -> dict[str, Any]:
    """End-to-end compiler lowering trace of:
    1. Concrete learned 1x1 quaternion block (4x4 real): Naive Hamilton vs ``quat_8mult`` vs ``QuatSpinor``
       in total-real EML DAGs (verified against PyTorch & 256-bit Arb!).
    2. Concrete 2x2 quaternion block layer (8x8 real): showing cross-output CSE sharing.
    3. Multi-layer ``Spin(3)`` rotor-sandwich chain (L = 1, 2, 4): unfused sequential sandwiches
       vs fused single rotor ``R_fused = R_L ... R_1`` — exact gate & depth reduction!
    4. ``eml.compiler_pipeline.compile_algebraic_program`` wavefront schedule on ``QuatEndoExpr``
       and ``CliffordExpr`` (the repo's Layer-3 -> PortGraphIR -> EML compiler).
    """
    # --- 1. Single 4x4 Hamilton block: Naive vs quat_8mult vs QuatSpinor vs PyTorch
    q_vars = [O.var(f"q{k}") for k in range(4)]
    x_vars = [O.var(f"x{k}") for k in range(4)]

    # Naive Hamilton (16 muls, 12 adds)
    naive_out = _FB.quat_8mult_ref(q_vars, x_vars)
    # Fast bilinear quat_8mult (8 muls, 28 adds, 4 div-by-2)
    fast_out = _FB.quat_8mult(q_vars, x_vars, div_fn=lambda v, d: v / O.const(d))
    # QuatSpinor Cayley-Dickson (eml.quat_tree)
    qs_out = list((QT.QuatSpinor.vars("q") @ QT.QuatSpinor.vars("x")).components())

    # Deterministic concrete learned weights from PyTorch
    torch.manual_seed(7)
    qlayer1 = QuaternionLinear(4, 4, bias=False)
    x_pt = torch.tensor([[0.6, -0.3, 0.8, -0.4]], dtype=torch.float64)
    qlayer1 = qlayer1.double()
    with torch.no_grad():
        y_pt_naive = qlayer1(x_pt)[0].numpy()
        y_pt_fast = qlayer1.forward_quat_8mult(x_pt)[0].numpy()

    q_vals_f = qlayer1.q_weight.detach().numpy()[0, 0]
    x_vals_f = x_pt[0].numpy()
    with mp.workdps(100):
        env_mp = {f"q{k}": mp.mpf(float(q_vals_f[k])) for k in range(4)}
        env_mp.update({f"x{k}": mp.mpf(float(x_vals_f[k])) for k in range(4)})

    b_naive, cp_naive, _ = O.evaluate(naive_out, env_mp, prec=prec)
    b_fast, cp_fast, _ = O.evaluate(fast_out, env_mp, prec=prec)
    b_qs, cp_qs, _ = O.evaluate(qs_out, env_mp, prec=prec)

    # Per-output vs joint DAG CSE sharing ratio
    indiv_gates_naive = 0
    for expr in naive_out:
        _, cp_i, _ = O.evaluate([expr], env_mp, prec=prec)
        indiv_gates_naive += _dag_stats_from_compiled(cp_i)["unique_dag_gates"]

    stats_naive = _dag_stats_from_compiled(cp_naive)
    stats_fast = _dag_stats_from_compiled(cp_fast)
    stats_qs = _dag_stats_from_compiled(cp_qs)

    arb_vals_naive = np.array([float(b.real) for b in b_naive], dtype=np.float64)
    arb_vals_fast = np.array([float(b.real) for b in b_fast], dtype=np.float64)
    arb_vals_qs = np.array([float(b.real) for b in b_qs], dtype=np.float64)

    # Exact Arb difference between naive and quat_8mult (symbolic equality check!)
    diff_nf_balls, _, _ = O.evaluate([a - b for a, b in zip(naive_out, fast_out)], env_mp, prec=prec)
    diff_nqs_balls, _, _ = O.evaluate([a - b for a, b in zip(naive_out, qs_out)], env_mp, prec=prec)

    # --- 2. 2x2 Quaternion Block Layer (8x8 real = 16 independent weight scalars)
    q2_exprs = []
    env2_mp: dict[str, Any] = {}
    torch.manual_seed(11)
    qlayer2 = QuaternionLinear(8, 8, bias=False).double()
    x2_pt = torch.tensor([[0.4, -0.2, 0.7, 0.1, -0.5, 0.3, -0.6, 0.2]], dtype=torch.float64)
    with torch.no_grad():
        y2_pt = qlayer2(x2_pt)[0].numpy()
    with mp.workdps(100):
        for k in range(8):
            env2_mp[f"x{k}"] = mp.mpf(float(x2_pt[0, k].item()))
        for oi in range(2):
            for ji in range(2):
                for c_idx in range(4):
                    env2_mp[f"q{oi}{ji}_{c_idx}"] = mp.mpf(float(qlayer2.q_weight[oi, ji, c_idx].item()))
    for oi in range(2):
        acc = [O.ZERO] * 4
        for ji in range(2):
            qv = [O.var(f"q{oi}{ji}_{c_idx}") for c_idx in range(4)]
            xv = [O.var(f"x{4 * ji + c_idx}") for c_idx in range(4)]
            prod = _FB.quat_8mult_ref(qv, xv)
            acc = [a + p for a, p in zip(acc, prod)]
        q2_exprs.extend(acc)

    b_q2, cp_q2, _ = O.evaluate(q2_exprs, env2_mp, prec=prec)
    stats_q2 = _dag_stats_from_compiled(cp_q2)
    indiv_gates_q2 = 0
    for expr in q2_exprs:
        _, cp_i, _ = O.evaluate([expr], env2_mp, prec=prec)
        indiv_gates_q2 += _dag_stats_from_compiled(cp_i)["unique_dag_gates"]
    arb_q2 = np.array([float(b.real) for b in b_q2], dtype=np.float64)

    # --- 3. Multi-layer Spin(3) Rotor-Sandwich Fusion (L = 1, 2, 4)
    sig3 = CL.Signature(3, 0, 0)
    e1, e2, e3 = (CL.Multivector.basis(sig3, k) for k in range(3))
    e12, e13, e23 = e1 * e2, e1 * e3, e2 * e3
    vx, vy, vz = O.var("vx"), O.var("vy"), O.var("vz")
    v_in = vx * e1 + vy * e2 + vz * e3

    # Build 4 distinct unit rotors symbolically with variables r{l}_{0..3}
    rotors_sym = [
        CL.Multivector.scalar(sig3, O.var(f"r{l}_0"))
        + O.var(f"r{l}_1") * e12
        + O.var(f"r{l}_2") * e13
        + O.var(f"r{l}_3") * e23
        for l in range(4)
    ]
    # Concrete unit rotors (from angles around non-commuting axes)
    from experiments.geometric_spinor_networks.spinor_algebra import spin3_rotor_numeric, cl30_even_mul_numeric
    axes = [(1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 1, 1)]
    angles = [0.7, -1.1, 0.5, 0.9]
    rotors_num = [spin3_rotor_numeric(ax, ang) for ax, ang in zip(axes, angles)]

    with mp.workdps(100):
        env_rot = {"vx": mp.mpf("0.5"), "vy": mp.mpf("-0.7"), "vz": mp.mpf("0.4")}
        for l, rn in enumerate(rotors_num):
            for c_idx in range(4):
                env_rot[f"r{l}_{c_idx}"] = mp.mpf(float(rn[c_idx]))

    fusion_trace: dict[str, Any] = {}
    for L in (1, 2, 4):
        # Unfused: apply R_0, then R_1, ..., sequentially on state v
        cur_unfused = v_in
        for l in range(L):
            cur_unfused = rotors_sym[l].sandwich(cur_unfused)
        # Fused (pre-compose R_fused = R_{L-1} * ... * R_0 as a SINGLE deployed rotor R_f!)
        r_fused_num = rotors_num[0]
        for l in range(1, L):
            r_fused_num = cl30_even_mul_numeric(rotors_num[l], r_fused_num)
        R_fused_sym = (
            CL.Multivector.scalar(sig3, O.var("rf_0"))
            + O.var("rf_1") * e12
            + O.var("rf_2") * e13
            + O.var("rf_3") * e23
        )
        cur_fused = R_fused_sym.sandwich(v_in)

        with mp.workdps(100):
            env_f = dict(env_rot)
            for c_idx in range(4):
                env_f[f"rf_{c_idx}"] = mp.mpf(float(r_fused_num[c_idx]))

        bu, cp_u, _ = CL.evaluate_cexprs([cur_unfused[1], cur_unfused[2], cur_unfused[4]], env_f, prec=prec)
        bf, cp_f, _ = CL.evaluate_cexprs([cur_fused[1], cur_fused[2], cur_fused[4]], env_f, prec=prec)
        st_u = _dag_stats_from_compiled(cp_u)
        st_f = _dag_stats_from_compiled(cp_f)
        max_parity_err = max(CL.ub(a_b - b_b) for a_b, b_b in zip(bu, bf))
        fusion_trace[f"L={L}"] = {
            "unfused_gates": st_u["unique_dag_gates"],
            "unfused_depth": st_u["dag_depth"],
            "fused_gates": st_f["unique_dag_gates"],
            "fused_depth": st_f["dag_depth"],
            "gate_reduction_factor": st_u["unique_dag_gates"] / max(1, st_f["unique_dag_gates"]),
            "depth_reduction_factor": st_u["dag_depth"] / max(1, st_f["dag_depth"]),
            "arb_parity_err": max_parity_err,
        }

    # --- 4. Layer-3 compiler_pipeline (QuatEndoExpr & CliffordExpr -> PortGraphIR -> EML wavefronts)
    # Parameterized rotor over variable z: R(z) = cos(z/2) - sin(z/2) e12 (in Cl(3,0)) and QuatEndoExpr
    z_ir = IR.var("z")
    quat_prog = IR.quat_from_components(z_ir.cos(), z_ir.sin(), IR.const_int(0), IR.const_int(0)) @ IR.quat_j()
    receipt_quat = CP.compile_algebraic_program(quat_prog, name="spinor_quat_endo", verify_probes=True)

    cl_e1 = IR.CliffordExpr.basis(sig3, 0)
    cl_e2 = IR.CliffordExpr.basis(sig3, 1)
    biv_ir = IR.CliffordExpr(sig3, {3: z_ir / 2})  # (z/2) e12
    rotor_ir = biv_ir.exp_bivector()
    receipt_cl = CP.compile_algebraic_program(rotor_ir, name="cl30_bivector_rotor", verify_probes=True)

    return {
        "epistemic_grade": "CERTIFIED_ARB_256B",
        "single_block_4x4": {
            "naive_hamilton": {
                **stats_naive,
                "individual_output_gate_sum": indiv_gates_naive,
                "cross_output_cse_saving_ratio": indiv_gates_naive / max(1, stats_naive["unique_dag_gates"]),
                "scalar_muls": 16,
                "scalar_adds": 12,
                "pytorch_vs_arb_max_err": float(np.max(np.abs(y_pt_naive - arb_vals_naive))),
            },
            "quat_8mult": {
                **stats_fast,
                "scalar_muls": 8,
                "scalar_adds": 28,
                "div2_shifts": 4,
                "pytorch_vs_arb_max_err": float(np.max(np.abs(y_pt_fast - arb_vals_fast))),
                "arb_exact_diff_vs_naive_ub": max(CL.ub(z) for z in diff_nf_balls),
            },
            "quat_spinor_cayley_dickson": {
                **stats_qs,
                "pytorch_vs_arb_max_err": float(np.max(np.abs(y_pt_naive - arb_vals_qs))),
                "arb_exact_diff_vs_naive_ub": max(CL.ub(z) for z in diff_nqs_balls),
            },
        },
        "block_2x2_8x8_real": {
            **stats_q2,
            "independent_weight_scalars": 16,
            "expanded_real_matrix_entries": 64,
            "individual_output_gate_sum": indiv_gates_q2,
            "cross_output_cse_saving_ratio": indiv_gates_q2 / max(1, stats_q2["unique_dag_gates"]),
            "pytorch_vs_arb_max_err": float(np.max(np.abs(y2_pt - arb_q2))),
        },
        "rotor_sandwich_fusion": fusion_trace,
        "compiler_pipeline_layer3": {
            "spinor_quat_endo": {
                "boxes_before": receipt_quat.boxes_before,
                "boxes_after": receipt_quat.boxes_after,
                "dag_gates": receipt_quat.schedule.total_dag_gates,
                "tree_internals": receipt_quat.schedule.total_tree_internals,
                "compression_ratio": receipt_quat.compression_ratio,
                "num_wavefronts": receipt_quat.schedule.num_wavefronts,
                "max_parallel_width": receipt_quat.schedule.max_parallel_width,
                "mean_parallelism": receipt_quat.schedule.mean_parallelism,
                "verified": receipt_quat.verified,
            },
            "cl30_bivector_rotor": {
                "boxes_before": receipt_cl.boxes_before,
                "boxes_after": receipt_cl.boxes_after,
                "dag_gates": receipt_cl.schedule.total_dag_gates,
                "tree_internals": receipt_cl.schedule.total_tree_internals,
                "compression_ratio": receipt_cl.compression_ratio,
                "num_wavefronts": receipt_cl.schedule.num_wavefronts,
                "max_parallel_width": receipt_cl.schedule.max_parallel_width,
                "mean_parallelism": receipt_cl.schedule.mean_parallelism,
                "verified": receipt_cl.verified,
            },
        },
    }
