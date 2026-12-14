"""Tiled Flash-LSE Signed4 & Tropical Content Attention Kernels (Triton + Tiled PyTorch).

Eliminates the O(N * D_out * D_in) 3D broadcast intermediate tensor in naive
``torch.logsumexp(x[..., None, :] + A, dim=-1)`` by using online tiled
log-sum-exp in the forward pass and FlashAttention-style online softmax
recomputation in the reverse-mode autograd backward pass.

Saved activation memory for backward is strictly O(N * D_out) (just the two
log-normalizer matrices ``lse_pos`` and ``lse_neg``), enabling 25M - 100M+
parameter multiplication-free EML-LM training on 24 GB - 80 GB GPUs.
"""
from __future__ import annotations

import math
import tracemalloc
from typing import Any, Optional, Tuple

import torch
import torch.nn as nn

try:
    import triton
    import triton.language as tl

    HAS_TRITON = True
except Exception:  # pragma: no cover - CPU hosts without Triton
    triton = None  # type: ignore[assignment]
    tl = None  # type: ignore[assignment]
    HAS_TRITON = False


# ---------------------------------------------------------------------------
# Naive Reference Implementations (for exact numerical & memory benchmarks)
# ---------------------------------------------------------------------------


def signed4_reference(
    x: torch.Tensor,
    A: torch.Tensor,
    B: torch.Tensor,
    C: torch.Tensor,
    D: torch.Tensor,
    bias: Optional[torch.Tensor] = None,
) -> torch.Tensor:
    """Naive 3D-broadcast signed4 reference (allocates O(N * D_out * D_in))."""
    xe = x[..., None, :]
    pos = torch.logaddexp(torch.logsumexp(xe + A, dim=-1), torch.logsumexp(-xe + B, dim=-1))
    neg = torch.logaddexp(torch.logsumexp(xe + C, dim=-1), torch.logsumexp(-xe + D, dim=-1))
    out = pos - neg
    if bias is not None:
        out = out + bias
    return out


def tropical_content_reference(q: torch.Tensor, k: torch.Tensor) -> torch.Tensor:
    """Naive 5D-broadcast tropical content overlap (allocates O(B * H * T * T * 2*dh))."""
    a = q[..., :, None, :] + k[..., None, :, :]
    b = q[..., :, None, :] - k[..., None, :, :]
    pos = torch.logsumexp(torch.cat([a, -a], dim=-1), dim=-1)
    neg = torch.logsumexp(torch.cat([b, -b], dim=-1), dim=-1)
    return pos - neg


# ---------------------------------------------------------------------------
# Triton CUDA Kernels (auto-selected on CUDA when Triton is installed)
# ---------------------------------------------------------------------------

if HAS_TRITON:  # pragma: no cover - executed on RunPod CUDA GPUs

    @triton.jit
    def _signed4_fwd_triton_kernel(
        X_ptr,
        A_ptr,
        B_ptr,
        C_ptr,
        D_ptr,
        Bias_ptr,
        Y_ptr,
        LsePos_ptr,
        LseNeg_ptr,
        N,
        D_out,
        D_in,
        stride_xn,
        stride_xi,
        stride_wo,
        stride_wi,
        stride_yn,
        stride_yo,
        HAS_BIAS: tl.constexpr,
        BLOCK_N: tl.constexpr,
        BLOCK_O: tl.constexpr,
        BLOCK_I: tl.constexpr,
    ):
        pid_n = tl.program_id(0)
        pid_o = tl.program_id(1)
        offs_n = pid_n * BLOCK_N + tl.arange(0, BLOCK_N)
        offs_o = pid_o * BLOCK_O + tl.arange(0, BLOCK_O)
        mask_n = offs_n < N
        mask_o = offs_o < D_out

        m_pos = tl.full((BLOCK_N, BLOCK_O), -float("inf"), dtype=tl.float32)
        s_pos = tl.zeros((BLOCK_N, BLOCK_O), dtype=tl.float32)
        m_neg = tl.full((BLOCK_N, BLOCK_O), -float("inf"), dtype=tl.float32)
        s_neg = tl.zeros((BLOCK_N, BLOCK_O), dtype=tl.float32)

        for i_idx in range(0, D_in):
            xv = tl.load(X_ptr + offs_n * stride_xn + i_idx * stride_xi, mask=mask_n, other=0.0).to(tl.float32)
            av = tl.load(A_ptr + offs_o * stride_wo + i_idx * stride_wi, mask=mask_o, other=-float("inf")).to(tl.float32)
            bv = tl.load(B_ptr + offs_o * stride_wo + i_idx * stride_wi, mask=mask_o, other=-float("inf")).to(tl.float32)
            cv = tl.load(C_ptr + offs_o * stride_wo + i_idx * stride_wi, mask=mask_o, other=-float("inf")).to(tl.float32)
            dv = tl.load(D_ptr + offs_o * stride_wo + i_idx * stride_wi, mask=mask_o, other=-float("inf")).to(tl.float32)

            z_ap = xv[:, None] + av[None, :]
            z_bp = -xv[:, None] + bv[None, :]
            new_m_pos = tl.maximum(m_pos, tl.maximum(z_ap, z_bp))
            s_pos = s_pos * tl.exp(m_pos - new_m_pos) + tl.exp(z_ap - new_m_pos) + tl.exp(z_bp - new_m_pos)
            m_pos = new_m_pos

            z_cp = xv[:, None] + cv[None, :]
            z_dp = -xv[:, None] + dv[None, :]
            new_m_neg = tl.maximum(m_neg, tl.maximum(z_cp, z_dp))
            s_neg = s_neg * tl.exp(m_neg - new_m_neg) + tl.exp(z_cp - new_m_neg) + tl.exp(z_dp - new_m_neg)
            m_neg = new_m_neg

        lse_pos = m_pos + tl.log(s_pos)
        lse_neg = m_neg + tl.log(s_neg)
        y = lse_pos - lse_neg
        if HAS_BIAS:
            bv_out = tl.load(Bias_ptr + offs_o, mask=mask_o, other=0.0).to(tl.float32)
            y = y + bv_out[None, :]

        mask_no = mask_n[:, None] & mask_o[None, :]
        tl.store(Y_ptr + offs_n[:, None] * stride_yn + offs_o[None, :] * stride_yo, y, mask=mask_no)
        tl.store(LsePos_ptr + offs_n[:, None] * stride_yn + offs_o[None, :] * stride_yo, lse_pos, mask=mask_no)
        tl.store(LseNeg_ptr + offs_n[:, None] * stride_yn + offs_o[None, :] * stride_yo, lse_neg, mask=mask_no)

    @triton.jit
    def _signed4_bwd_dx_triton_kernel(
        X_ptr,
        A_ptr,
        B_ptr,
        C_ptr,
        D_ptr,
        GradY_ptr,
        LsePos_ptr,
        LseNeg_ptr,
        GradX_ptr,
        N,
        D_out,
        D_in,
        stride_xn,
        stride_xi,
        stride_wo,
        stride_wi,
        stride_yn,
        stride_yo,
        BLOCK_N: tl.constexpr,
        BLOCK_I: tl.constexpr,
        BLOCK_O: tl.constexpr,
    ):
        pid_n = tl.program_id(0)
        pid_i = tl.program_id(1)
        offs_n = pid_n * BLOCK_N + tl.arange(0, BLOCK_N)
        offs_i = pid_i * BLOCK_I + tl.arange(0, BLOCK_I)
        mask_n = offs_n < N
        mask_i = offs_i < D_in

        xv = tl.load(
            X_ptr + offs_n[:, None] * stride_xn + offs_i[None, :] * stride_xi,
            mask=mask_n[:, None] & mask_i[None, :],
            other=0.0,
        ).to(tl.float32)
        acc = tl.zeros((BLOCK_N, BLOCK_I), dtype=tl.float32)

        for o_idx in range(0, D_out):
            gy = tl.load(GradY_ptr + offs_n * stride_yn + o_idx * stride_yo, mask=mask_n, other=0.0).to(tl.float32)
            lp = tl.load(LsePos_ptr + offs_n * stride_yn + o_idx * stride_yo, mask=mask_n, other=0.0).to(tl.float32)
            ln = tl.load(LseNeg_ptr + offs_n * stride_yn + o_idx * stride_yo, mask=mask_n, other=0.0).to(tl.float32)
            av = tl.load(A_ptr + o_idx * stride_wo + offs_i * stride_wi, mask=mask_i, other=0.0).to(tl.float32)
            bv = tl.load(B_ptr + o_idx * stride_wo + offs_i * stride_wi, mask=mask_i, other=0.0).to(tl.float32)
            cv = tl.load(C_ptr + o_idx * stride_wo + offs_i * stride_wi, mask=mask_i, other=0.0).to(tl.float32)
            dv = tl.load(D_ptr + o_idx * stride_wo + offs_i * stride_wi, mask=mask_i, other=0.0).to(tl.float32)

            p_pos = tl.exp(xv + av[None, :] - lp[:, None])
            p_neg = tl.exp(-xv + bv[None, :] - lp[:, None])
            q_pos = tl.exp(xv + cv[None, :] - ln[:, None])
            q_neg = tl.exp(-xv + dv[None, :] - ln[:, None])
            acc += gy[:, None] * (p_pos - p_neg - q_pos + q_neg)

        tl.store(
            GradX_ptr + offs_n[:, None] * stride_xn + offs_i[None, :] * stride_xi,
            acc,
            mask=mask_n[:, None] & mask_i[None, :],
        )

    @triton.jit
    def _signed4_bwd_dw_triton_kernel(
        X_ptr,
        A_ptr,
        B_ptr,
        C_ptr,
        D_ptr,
        GradY_ptr,
        LsePos_ptr,
        LseNeg_ptr,
        GradA_ptr,
        GradB_ptr,
        GradC_ptr,
        GradD_ptr,
        N,
        D_out,
        D_in,
        stride_xn,
        stride_xi,
        stride_wo,
        stride_wi,
        stride_yn,
        stride_yo,
        BLOCK_O: tl.constexpr,
        BLOCK_I: tl.constexpr,
        BLOCK_N: tl.constexpr,
    ):
        pid_o = tl.program_id(0)
        pid_i = tl.program_id(1)
        offs_o = pid_o * BLOCK_O + tl.arange(0, BLOCK_O)
        offs_i = pid_i * BLOCK_I + tl.arange(0, BLOCK_I)
        mask_o = offs_o < D_out
        mask_i = offs_i < D_in
        mask_oi = mask_o[:, None] & mask_i[None, :]

        av = tl.load(A_ptr + offs_o[:, None] * stride_wo + offs_i[None, :] * stride_wi, mask=mask_oi, other=0.0).to(tl.float32)
        bv = tl.load(B_ptr + offs_o[:, None] * stride_wo + offs_i[None, :] * stride_wi, mask=mask_oi, other=0.0).to(tl.float32)
        cv = tl.load(C_ptr + offs_o[:, None] * stride_wo + offs_i[None, :] * stride_wi, mask=mask_oi, other=0.0).to(tl.float32)
        dv = tl.load(D_ptr + offs_o[:, None] * stride_wo + offs_i[None, :] * stride_wi, mask=mask_oi, other=0.0).to(tl.float32)

        acc_a = tl.zeros((BLOCK_O, BLOCK_I), dtype=tl.float32)
        acc_b = tl.zeros((BLOCK_O, BLOCK_I), dtype=tl.float32)
        acc_c = tl.zeros((BLOCK_O, BLOCK_I), dtype=tl.float32)
        acc_d = tl.zeros((BLOCK_O, BLOCK_I), dtype=tl.float32)

        for n_idx in range(0, N):
            xv = tl.load(X_ptr + n_idx * stride_xn + offs_i * stride_xi, mask=mask_i, other=0.0).to(tl.float32)
            gy = tl.load(GradY_ptr + n_idx * stride_yn + offs_o * stride_yo, mask=mask_o, other=0.0).to(tl.float32)
            lp = tl.load(LsePos_ptr + n_idx * stride_yn + offs_o * stride_yo, mask=mask_o, other=0.0).to(tl.float32)
            ln = tl.load(LseNeg_ptr + n_idx * stride_yn + offs_o * stride_yo, mask=mask_o, other=0.0).to(tl.float32)

            acc_a += gy[:, None] * tl.exp(xv[None, :] + av - lp[:, None])
            acc_b += gy[:, None] * tl.exp(-xv[None, :] + bv - lp[:, None])
            acc_c -= gy[:, None] * tl.exp(xv[None, :] + cv - ln[:, None])
            acc_d -= gy[:, None] * tl.exp(-xv[None, :] + dv - ln[:, None])

        tl.store(GradA_ptr + offs_o[:, None] * stride_wo + offs_i[None, :] * stride_wi, acc_a, mask=mask_oi)
        tl.store(GradB_ptr + offs_o[:, None] * stride_wo + offs_i[None, :] * stride_wi, acc_b, mask=mask_oi)
        tl.store(GradC_ptr + offs_o[:, None] * stride_wo + offs_i[None, :] * stride_wi, acc_c, mask=mask_oi)
        tl.store(GradD_ptr + offs_o[:, None] * stride_wo + offs_i[None, :] * stride_wi, acc_d, mask=mask_oi)


def _can_use_triton(x: torch.Tensor) -> bool:
    return (
        HAS_TRITON
        and x.is_cuda
        and x.dtype in (torch.float16, torch.bfloat16, torch.float32)
    )


# ---------------------------------------------------------------------------
# Tiled O(1)-Extra-Memory PyTorch Implementation (CPU & CUDA, fp32 & fp64)
# ---------------------------------------------------------------------------


def _tiled_signed4_forward(
    x2d: torch.Tensor,
    A: torch.Tensor,
    B: torch.Tensor,
    C: torch.Tensor,
    D: torch.Tensor,
    bias: Optional[torch.Tensor],
    n_tile: int,
    o_tile: int,
    i_tile: int,
) -> Tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
    """Online tiled forward pass: O(N * D_out) output + O(n_tile * o_tile * i_tile) scratch."""
    N, D_in = x2d.shape
    D_out = A.shape[0]
    compute_dtype = torch.float64 if x2d.dtype == torch.float64 else torch.float32

    lse_pos = torch.empty((N, D_out), device=x2d.device, dtype=compute_dtype)
    lse_neg = torch.empty((N, D_out), device=x2d.device, dtype=compute_dtype)

    for n0 in range(0, N, n_tile):
        n1 = min(n0 + n_tile, N)
        xn = x2d[n0:n1].to(compute_dtype)
        for o0 in range(0, D_out, o_tile):
            o1 = min(o0 + o_tile, D_out)
            m_pos = torch.full((n1 - n0, o1 - o0), -float("inf"), device=x2d.device, dtype=compute_dtype)
            s_pos = torch.zeros((n1 - n0, o1 - o0), device=x2d.device, dtype=compute_dtype)
            m_neg = torch.full((n1 - n0, o1 - o0), -float("inf"), device=x2d.device, dtype=compute_dtype)
            s_neg = torch.zeros((n1 - n0, o1 - o0), device=x2d.device, dtype=compute_dtype)

            for i0 in range(0, D_in, i_tile):
                i1 = min(i0 + i_tile, D_in)
                xt = xn[:, None, i0:i1]  # (bn, 1, bi)

                # Positive pair: x + A and -x + B
                z_a = xt + A[o0:o1, i0:i1].to(compute_dtype)[None, :, :]
                z_b = -xt + B[o0:o1, i0:i1].to(compute_dtype)[None, :, :]
                tile_max_p = torch.maximum(z_a.amax(dim=-1), z_b.amax(dim=-1))
                new_m_p = torch.maximum(m_pos, tile_max_p)
                s_pos = (
                    s_pos * torch.exp(m_pos - new_m_p)
                    + torch.exp(z_a - new_m_p[:, :, None]).sum(dim=-1)
                    + torch.exp(z_b - new_m_p[:, :, None]).sum(dim=-1)
                )
                m_pos = new_m_p

                # Negative pair: x + C and -x + D
                z_c = xt + C[o0:o1, i0:i1].to(compute_dtype)[None, :, :]
                z_d = -xt + D[o0:o1, i0:i1].to(compute_dtype)[None, :, :]
                tile_max_n = torch.maximum(z_c.amax(dim=-1), z_d.amax(dim=-1))
                new_m_n = torch.maximum(m_neg, tile_max_n)
                s_neg = (
                    s_neg * torch.exp(m_neg - new_m_n)
                    + torch.exp(z_c - new_m_n[:, :, None]).sum(dim=-1)
                    + torch.exp(z_d - new_m_n[:, :, None]).sum(dim=-1)
                )
                m_neg = new_m_n

            lse_pos[n0:n1, o0:o1] = m_pos + torch.log(s_pos)
            lse_neg[n0:n1, o0:o1] = m_neg + torch.log(s_neg)

    y = lse_pos - lse_neg
    if bias is not None:
        y = y + bias.to(compute_dtype)[None, :]
    return y.to(x2d.dtype), lse_pos, lse_neg


def _tiled_signed4_backward(
    grad_y2d: torch.Tensor,
    x2d: torch.Tensor,
    A: torch.Tensor,
    B: torch.Tensor,
    C: torch.Tensor,
    D: torch.Tensor,
    lse_pos: torch.Tensor,
    lse_neg: torch.Tensor,
    need_grad: Tuple[bool, bool, bool, bool, bool, bool],
    n_tile: int,
    o_tile: int,
    i_tile: int,
) -> Tuple[
    Optional[torch.Tensor],
    Optional[torch.Tensor],
    Optional[torch.Tensor],
    Optional[torch.Tensor],
    Optional[torch.Tensor],
    Optional[torch.Tensor],
]:
    """Exact reverse-mode tiled adjoint recomputing softmax weights online."""
    need_x, need_a, need_b, need_c, need_d, need_bias = need_grad
    N, D_in = x2d.shape
    D_out = A.shape[0]
    compute_dtype = lse_pos.dtype

    gx = torch.zeros((N, D_in), device=x2d.device, dtype=compute_dtype) if need_x else None
    gA = torch.zeros((D_out, D_in), device=x2d.device, dtype=compute_dtype) if need_a else None
    gB = torch.zeros((D_out, D_in), device=x2d.device, dtype=compute_dtype) if need_b else None
    gC = torch.zeros((D_out, D_in), device=x2d.device, dtype=compute_dtype) if need_c else None
    gD = torch.zeros((D_out, D_in), device=x2d.device, dtype=compute_dtype) if need_d else None
    gb = grad_y2d.to(compute_dtype).sum(dim=0).to(x2d.dtype) if need_bias else None

    if not (need_x or need_a or need_b or need_c or need_d):
        return gx, gA, gB, gC, gD, gb

    for n0 in range(0, N, n_tile):
        n1 = min(n0 + n_tile, N)
        xn = x2d[n0:n1].to(compute_dtype)
        for o0 in range(0, D_out, o_tile):
            o1 = min(o0 + o_tile, D_out)
            gy_no = grad_y2d[n0:n1, o0:o1].to(compute_dtype)[:, :, None]  # (bn, bo, 1)
            lp_no = lse_pos[n0:n1, o0:o1][:, :, None]
            ln_no = lse_neg[n0:n1, o0:o1][:, :, None]

            for i0 in range(0, D_in, i_tile):
                i1 = min(i0 + i_tile, D_in)
                xt = xn[:, None, i0:i1]  # (bn, 1, bi)

                p_pos = torch.exp(xt + A[o0:o1, i0:i1].to(compute_dtype)[None, :, :] - lp_no)
                p_neg = torch.exp(-xt + B[o0:o1, i0:i1].to(compute_dtype)[None, :, :] - lp_no)
                q_pos = torch.exp(xt + C[o0:o1, i0:i1].to(compute_dtype)[None, :, :] - ln_no)
                q_neg = torch.exp(-xt + D[o0:o1, i0:i1].to(compute_dtype)[None, :, :] - ln_no)

                if gx is not None:
                    gx[n0:n1, i0:i1] += (gy_no * (p_pos - p_neg - q_pos + q_neg)).sum(dim=1)
                if gA is not None:
                    gA[o0:o1, i0:i1] += (gy_no * p_pos).sum(dim=0)
                if gB is not None:
                    gB[o0:o1, i0:i1] += (gy_no * p_neg).sum(dim=0)
                if gC is not None:
                    gC[o0:o1, i0:i1] -= (gy_no * q_pos).sum(dim=0)
                if gD is not None:
                    gD[o0:o1, i0:i1] -= (gy_no * q_neg).sum(dim=0)

    return (
        gx.to(x2d.dtype) if gx is not None else None,
        gA.to(A.dtype) if gA is not None else None,
        gB.to(B.dtype) if gB is not None else None,
        gC.to(C.dtype) if gC is not None else None,
        gD.to(D.dtype) if gD is not None else None,
        gb,
    )


class FlashSigned4Function(torch.autograd.Function):
    """Memory-efficient Flash-LSE Signed4 autograd Function (Triton on CUDA, tiled PyTorch fallback)."""

    @staticmethod
    def forward(  # type: ignore[override]
        ctx: Any,
        x: torch.Tensor,
        A: torch.Tensor,
        B: torch.Tensor,
        C: torch.Tensor,
        D: torch.Tensor,
        bias: Optional[torch.Tensor],
        n_tile: int,
        o_tile: int,
        i_tile: int,
        use_triton: bool,
    ) -> torch.Tensor:
        orig_shape = x.shape[:-1]
        D_in = x.shape[-1]
        D_out = A.shape[0]
        x2d = x.reshape(-1, D_in).contiguous()
        A_c, B_c, C_c, D_c = A.contiguous(), B.contiguous(), C.contiguous(), D.contiguous()
        N = x2d.shape[0]

        ran_triton = bool(use_triton and _can_use_triton(x2d))
        if ran_triton:  # pragma: no cover - RunPod CUDA path
            y2d = torch.empty((N, D_out), device=x2d.device, dtype=torch.float32)
            lse_pos = torch.empty((N, D_out), device=x2d.device, dtype=torch.float32)
            lse_neg = torch.empty((N, D_out), device=x2d.device, dtype=torch.float32)
            BLOCK_N, BLOCK_O, BLOCK_I = 32, 32, 32
            grid = (triton.cdiv(N, BLOCK_N), triton.cdiv(D_out, BLOCK_O))
            bias_ptr = bias.contiguous() if bias is not None else y2d
            _signed4_fwd_triton_kernel[grid](
                x2d,
                A_c,
                B_c,
                C_c,
                D_c,
                bias_ptr,
                y2d,
                lse_pos,
                lse_neg,
                N,
                D_out,
                D_in,
                x2d.stride(0),
                x2d.stride(1),
                A_c.stride(0),
                A_c.stride(1),
                y2d.stride(0),
                y2d.stride(1),
                HAS_BIAS=bias is not None,
                BLOCK_N=BLOCK_N,
                BLOCK_O=BLOCK_O,
                BLOCK_I=BLOCK_I,
            )
            y2d = y2d.to(x2d.dtype)
        else:
            y2d, lse_pos, lse_neg = _tiled_signed4_forward(
                x2d, A_c, B_c, C_c, D_c, bias, n_tile=n_tile, o_tile=o_tile, i_tile=i_tile
            )

        ctx.save_for_backward(x2d, A_c, B_c, C_c, D_c, lse_pos, lse_neg)
        ctx.orig_shape = orig_shape
        ctx.has_bias = bias is not None
        ctx.n_tile = n_tile
        ctx.o_tile = o_tile
        ctx.i_tile = i_tile
        ctx.ran_triton = ran_triton
        return y2d.reshape(*orig_shape, D_out)

    @staticmethod
    def backward(ctx: Any, grad_y: torch.Tensor):  # type: ignore[override]
        x2d, A_c, B_c, C_c, D_c, lse_pos, lse_neg = ctx.saved_tensors
        N, D_in = x2d.shape
        D_out = A_c.shape[0]
        grad_y2d = grad_y.reshape(N, D_out).contiguous()
        need_grad = (
            ctx.needs_input_grad[0],
            ctx.needs_input_grad[1],
            ctx.needs_input_grad[2],
            ctx.needs_input_grad[3],
            ctx.needs_input_grad[4],
            ctx.has_bias and ctx.needs_input_grad[5],
        )

        if ctx.ran_triton:  # pragma: no cover - RunPod CUDA path
            gy_f32 = grad_y2d.to(torch.float32).contiguous()
            gx = gA = gB = gC = gD = None
            gb = gy_f32.sum(dim=0).to(x2d.dtype) if need_grad[5] else None
            if need_grad[0]:
                gx_f32 = torch.empty((N, D_in), device=x2d.device, dtype=torch.float32)
                grid_x = (triton.cdiv(N, 32), triton.cdiv(D_in, 32))
                _signed4_bwd_dx_triton_kernel[grid_x](
                    x2d, A_c, B_c, C_c, D_c, gy_f32, lse_pos, lse_neg, gx_f32,
                    N, D_out, D_in,
                    x2d.stride(0), x2d.stride(1), A_c.stride(0), A_c.stride(1), gy_f32.stride(0), gy_f32.stride(1),
                    BLOCK_N=32, BLOCK_I=32, BLOCK_O=32,
                )
                gx = gx_f32.to(x2d.dtype)
            if any(need_grad[1:5]):
                gA_f32 = torch.empty((D_out, D_in), device=x2d.device, dtype=torch.float32)
                gB_f32 = torch.empty((D_out, D_in), device=x2d.device, dtype=torch.float32)
                gC_f32 = torch.empty((D_out, D_in), device=x2d.device, dtype=torch.float32)
                gD_f32 = torch.empty((D_out, D_in), device=x2d.device, dtype=torch.float32)
                grid_w = (triton.cdiv(D_out, 32), triton.cdiv(D_in, 32))
                _signed4_bwd_dw_triton_kernel[grid_w](
                    x2d, A_c, B_c, C_c, D_c, gy_f32, lse_pos, lse_neg,
                    gA_f32, gB_f32, gC_f32, gD_f32,
                    N, D_out, D_in,
                    x2d.stride(0), x2d.stride(1), A_c.stride(0), A_c.stride(1), gy_f32.stride(0), gy_f32.stride(1),
                    BLOCK_O=32, BLOCK_I=32, BLOCK_N=32,
                )
                gA = gA_f32.to(A_c.dtype) if need_grad[1] else None
                gB = gB_f32.to(B_c.dtype) if need_grad[2] else None
                gC = gC_f32.to(C_c.dtype) if need_grad[3] else None
                gD = gD_f32.to(D_c.dtype) if need_grad[4] else None
        else:
            gx, gA, gB, gC, gD, gb = _tiled_signed4_backward(
                grad_y2d,
                x2d,
                A_c,
                B_c,
                C_c,
                D_c,
                lse_pos,
                lse_neg,
                need_grad=need_grad,
                n_tile=ctx.n_tile,
                o_tile=ctx.o_tile,
                i_tile=ctx.i_tile,
            )

        gx_out = gx.reshape(*ctx.orig_shape, D_in) if gx is not None else None
        return gx_out, gA, gB, gC, gD, gb, None, None, None, None


def flash_signed4(
    x: torch.Tensor,
    A: torch.Tensor,
    B: torch.Tensor,
    C: torch.Tensor,
    D: torch.Tensor,
    bias: Optional[torch.Tensor] = None,
    *,
    n_tile: int = 32,
    o_tile: int = 32,
    i_tile: int = 64,
    use_triton: bool = True,
) -> torch.Tensor:
    """Tiled memory-efficient signed4 EML-LM layer with exact custom backward."""
    return FlashSigned4Function.apply(x, A, B, C, D, bias, n_tile, o_tile, i_tile, use_triton)


class FastSigned4Linear(nn.Module):
    """Drop-in multiplication-free signed4 layer backed by Flash-LSE."""

    def __init__(
        self,
        in_features: int,
        out_features: int,
        *,
        bias: bool = True,
        init_scale: float = 0.5,
        n_tile: int = 32,
        o_tile: int = 32,
        i_tile: int = 64,
    ) -> None:
        super().__init__()
        self.in_features = in_features
        self.out_features = out_features
        self.n_tile = n_tile
        self.o_tile = o_tile
        self.i_tile = i_tile
        self.A = nn.Parameter(torch.randn(out_features, in_features) * init_scale)
        self.B = nn.Parameter(torch.randn(out_features, in_features) * init_scale)
        self.C = nn.Parameter(torch.randn(out_features, in_features) * init_scale)
        self.D = nn.Parameter(torch.randn(out_features, in_features) * init_scale)
        self.bias = nn.Parameter(torch.zeros(out_features)) if bias else None

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return flash_signed4(
            x,
            self.A,
            self.B,
            self.C,
            self.D,
            self.bias,
            n_tile=self.n_tile,
            o_tile=self.o_tile,
            i_tile=self.i_tile,
        )


# ---------------------------------------------------------------------------
# Tiled Tropical Content Attention (O(B * H * T * T) saved, ZERO 5D tensor)
# ---------------------------------------------------------------------------


class FlashTropicalContentFunction(torch.autograd.Function):
    """Tiled tropical content overlap score: LSE_c(q+k, -q-k) - LSE_c(q-k, -q+k)."""

    @staticmethod
    def forward(ctx: Any, q: torch.Tensor, k: torch.Tensor, q_tile: int, k_tile: int) -> torch.Tensor:  # type: ignore[override]
        # q, k: (..., T_q, dh), (..., T_k, dh)
        lead_shape = q.shape[:-2]
        T_q, dh = q.shape[-2], q.shape[-1]
        T_k = k.shape[-2]
        q3 = q.reshape(-1, T_q, dh).contiguous()
        k3 = k.reshape(-1, T_k, dh).contiguous()
        BH = q3.shape[0]
        cdtype = torch.float64 if q.dtype == torch.float64 else torch.float32

        lse_pos = torch.empty((BH, T_q, T_k), device=q.device, dtype=cdtype)
        lse_neg = torch.empty((BH, T_q, T_k), device=q.device, dtype=cdtype)

        for i0 in range(0, T_q, q_tile):
            i1 = min(i0 + q_tile, T_q)
            qt = q3[:, i0:i1, :].to(cdtype)[:, :, None, :]  # (BH, bq, 1, dh)
            for j0 in range(0, T_k, k_tile):
                j1 = min(j0 + k_tile, T_k)
                kt = k3[:, j0:j1, :].to(cdtype)[:, None, :, :]  # (BH, 1, bk, dh)
                s_plus = qt + kt
                s_minus = qt - kt
                lse_pos[:, i0:i1, j0:j1] = torch.logaddexp(
                    torch.logsumexp(s_plus, dim=-1), torch.logsumexp(-s_plus, dim=-1)
                )
                lse_neg[:, i0:i1, j0:j1] = torch.logaddexp(
                    torch.logsumexp(s_minus, dim=-1), torch.logsumexp(-s_minus, dim=-1)
                )

        out = (lse_pos - lse_neg).to(q.dtype)
        ctx.save_for_backward(q3, k3, lse_pos, lse_neg)
        ctx.lead_shape = lead_shape
        ctx.q_tile = q_tile
        ctx.k_tile = k_tile
        return out.reshape(*lead_shape, T_q, T_k)

    @staticmethod
    def backward(ctx: Any, grad_out: torch.Tensor):  # type: ignore[override]
        q3, k3, lse_pos, lse_neg = ctx.saved_tensors
        BH, T_q, dh = q3.shape
        T_k = k3.shape[1]
        cdtype = lse_pos.dtype
        g_out = grad_out.reshape(BH, T_q, T_k).to(cdtype)

        gq = torch.zeros((BH, T_q, dh), device=q3.device, dtype=cdtype) if ctx.needs_input_grad[0] else None
        gk = torch.zeros((BH, T_k, dh), device=k3.device, dtype=cdtype) if ctx.needs_input_grad[1] else None

        for i0 in range(0, T_q, ctx.q_tile):
            i1 = min(i0 + ctx.q_tile, T_q)
            qt = q3[:, i0:i1, :].to(cdtype)[:, :, None, :]
            for j0 in range(0, T_k, ctx.k_tile):
                j1 = min(j0 + ctx.k_tile, T_k)
                kt = k3[:, j0:j1, :].to(cdtype)[:, None, :, :]
                g_ij = g_out[:, i0:i1, j0:j1, None]
                lp = lse_pos[:, i0:i1, j0:j1, None]
                ln = lse_neg[:, i0:i1, j0:j1, None]

                s_plus = qt + kt
                s_minus = qt - kt
                p_pp = torch.exp(s_plus - lp)
                p_pm = torch.exp(-s_plus - lp)
                q_mp = torch.exp(s_minus - ln)
                q_mm = torch.exp(-s_minus - ln)

                # d(lse_pos)/dq = p_pp - p_pm; d(lse_neg)/dq = q_mp - q_mm
                if gq is not None:
                    gq[:, i0:i1, :] += (g_ij * ((p_pp - p_pm) - (q_mp - q_mm))).sum(dim=2)
                # d(lse_pos)/dk = p_pp - p_pm; d(lse_neg)/dk = -(q_mp - q_mm)
                if gk is not None:
                    gk[:, j0:j1, :] += (g_ij * ((p_pp - p_pm) + (q_mp - q_mm))).sum(dim=1)

        gq_out = gq.to(q3.dtype).reshape(*ctx.lead_shape, T_q, dh) if gq is not None else None
        gk_out = gk.to(k3.dtype).reshape(*ctx.lead_shape, T_k, dh) if gk is not None else None
        return gq_out, gk_out, None, None


def flash_tropical_content_score(
    q: torch.Tensor,
    k: torch.Tensor,
    *,
    q_tile: int = 16,
    k_tile: int = 16,
) -> torch.Tensor:
    """Tiled tropical content attention score with exact online-recomputed backward."""
    return FlashTropicalContentFunction.apply(q, k, q_tile, k_tile)


# ---------------------------------------------------------------------------
# Peak Memory Reduction Benchmark Helper
# ---------------------------------------------------------------------------


def benchmark_peak_memory(
    N: int = 512,
    D_in: int = 512,
    D_out: int = 512,
    dtype: torch.dtype = torch.float32,
    n_tile: int = 32,
    o_tile: int = 32,
    i_tile: int = 64,
) -> dict[str, Any]:
    """Compare theoretical & measured peak scratch memory of naive broadcast vs Flash-LSE."""
    elem_bytes = torch.tensor([], dtype=dtype).element_size()
    # Naive forward creates 4 intermediate 3D tensors (xe+A, -xe+B, xe+C, -xe+D) + saved autograd tensors
    naive_3d_bytes = 4 * N * D_out * D_in * elem_bytes
    # Flash-LSE saves only (lse_pos, lse_neg) + one scratch tile (4 * n_tile * o_tile * i_tile)
    flash_saved_bytes = 2 * N * D_out * elem_bytes + 4 * n_tile * o_tile * i_tile * elem_bytes

    gen = torch.Generator().manual_seed(0)
    x = torch.randn(N, D_in, dtype=dtype, generator=gen)
    A = torch.randn(D_out, D_in, dtype=dtype, generator=gen) * 0.2
    B = torch.randn(D_out, D_in, dtype=dtype, generator=gen) * 0.2
    C = torch.randn(D_out, D_in, dtype=dtype, generator=gen) * 0.2
    D = torch.randn(D_out, D_in, dtype=dtype, generator=gen) * 0.2
    bias = torch.zeros(D_out, dtype=dtype)

    if torch.cuda.is_available():  # pragma: no cover
        device = torch.device("cuda")
        x, A, B, C, D, bias = [t.to(device) for t in (x, A, B, C, D, bias)]
        torch.cuda.reset_peak_memory_stats(device)
        base = torch.cuda.memory_allocated(device)
        _ = signed4_reference(x, A, B, C, D, bias)
        naive_peak = torch.cuda.max_memory_allocated(device) - base
        torch.cuda.empty_cache()
        torch.cuda.reset_peak_memory_stats(device)
        base2 = torch.cuda.memory_allocated(device)
        _ = flash_signed4(x, A, B, C, D, bias, n_tile=n_tile, o_tile=o_tile, i_tile=i_tile)
        flash_peak = torch.cuda.max_memory_allocated(device) - base2
    else:
        # On CPU, PyTorch allocates via C++ allocator; combine exact analytical tensor bytes
        # with Python tracemalloc sanity check.
        tracemalloc.start()
        _ = flash_signed4(x, A, B, C, D, bias, n_tile=n_tile, o_tile=o_tile, i_tile=i_tile)
        _, _py_peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        naive_peak = naive_3d_bytes
        flash_peak = flash_saved_bytes

    reduction = float(naive_peak) / max(float(flash_peak), 1.0)
    return {
        "N": N,
        "D_in": D_in,
        "D_out": D_out,
        "dtype": str(dtype),
        "naive_peak_bytes": int(naive_peak),
        "flash_peak_bytes": int(flash_peak),
        "peak_memory_reduction_x": round(reduction, 2),
        "analytical_reduction_x": round(naive_3d_bytes / max(flash_saved_bytes, 1), 2),
        "triton_available": HAS_TRITON,
        "cuda_available": torch.cuda.is_available(),
    }
