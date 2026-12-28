#!/usr/bin/env python3
"""Pre-registered $0 3-Seed Length-Generalized State-Tracking Kill-Test (EML.SpinorCover).

Tests 8 matched-parameter (~2.2K params) recurrent architectures across 4 diagnostic
state-tracking task families (5 benchmarks: parity_mod2, mod8, mod3, unbounded_count,
s3_perm) and 3 paired seeds (101, 202, 303), training at T_train=32 and evaluating
exact length generalization at T_test in {32, 128, 256} (1x, 4x, 8x).

See PREREGISTRATION.md for locked architectures, hyperparameters, and decision gates.
"""
from __future__ import annotations

import argparse
import json
import math
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

ROOT = Path(__file__).resolve().parents[2]
OUT_JSON = ROOT / "docs" / "research" / "SPINOR_COVER_STATE_TRACKING.json"

SEEDS = [101, 202, 303]
T_TRAIN = 32
T_EVALS = [32, 128, 256]
N_EVAL = 1024
STEPS = 1000
BATCH_SIZE = 128
LR_MAX = 6e-3
LR_MIN = 1e-4
WARMUP_STEPS = 50
GRAD_CLIP = 1.0

# ---------------------------------------------------------------------------
# Group S_3 lookup tables (left composition: (g o p)[i] = g[p[i]])
# ---------------------------------------------------------------------------
S3_PERMS: list[tuple[int, int, int]] = [
    (0, 1, 2),  # 0: e
    (1, 2, 0),  # 1: r = (0 1 2)
    (2, 0, 1),  # 2: r^2
    (1, 0, 2),  # 3: s = (0 1)
    (2, 1, 0),  # 4: r s
    (0, 2, 1),  # 5: r^2 s = s r
]
_S3_IDX = {p: i for i, p in enumerate(S3_PERMS)}
_GEN_PERMS = [S3_PERMS[3], S3_PERMS[1]]  # 0 -> s=(0 1), 1 -> r=(0 1 2)
S3_TRANS = np.zeros((2, 6), dtype=np.int64)
for _g_idx, _g in enumerate(_GEN_PERMS):
    for _p_idx, _p in enumerate(S3_PERMS):
        _comp = (_g[_p[0]], _g[_p[1]], _g[_p[2]])
        S3_TRANS[_g_idx, _p_idx] = _S3_IDX[_comp]


@dataclass(frozen=True)
class TaskSpec:
    name: str
    family: str
    vocab_size: int
    n_out: int
    is_regression: bool
    chance_acc: float
    abelian_ceiling: float


TASKS: list[TaskSpec] = [
    TaskSpec("parity_mod2", "Task 1: Parity (mod 2)", 2, 2, False, 50.0, 100.0),
    TaskSpec("mod8", "Task 2a: Modular Count (mod 8)", 2, 8, False, 12.5, 100.0),
    TaskSpec("mod3", "Task 2b: Modular Count (mod 3)", 2, 3, False, 100.0 / 3.0, 100.0),
    TaskSpec("unbounded_count", "Task 3: Unbounded Running Count (+1/0/-1)", 3, 1, True, 0.0, 100.0),
    TaskSpec("s3_perm", "Task 4: Non-Abelian S_3 Composition", 2, 6, False, 100.0 / 6.0, 100.0 / 3.0),
]
TASK_MAP = {t.name: t for t in TASKS}


def sample_batch(
    task_name: str, batch_size: int, seq_len: int, rng: np.random.Generator
) -> tuple[torch.Tensor, torch.Tensor]:
    """Generate fresh i.i.d. (inputs, targets) of shape ([B, T], [B, T])."""
    if task_name == "parity_mod2":
        x = rng.integers(0, 2, size=(batch_size, seq_len), dtype=np.int64)
        y = np.cumsum(x, axis=1) % 2
        return torch.from_numpy(x), torch.from_numpy(y)

    if task_name == "mod8":
        x = rng.integers(0, 2, size=(batch_size, seq_len), dtype=np.int64)
        y = np.cumsum(x, axis=1) % 8
        return torch.from_numpy(x), torch.from_numpy(y)

    if task_name == "mod3":
        x = rng.integers(0, 2, size=(batch_size, seq_len), dtype=np.int64)
        y = np.cumsum(x, axis=1) % 3
        return torch.from_numpy(x), torch.from_numpy(y)

    if task_name == "unbounded_count":
        # Per-sequence 50/50 positive or negative drift so E[|c_T|] grows cleanly:
        # ~9.6 (T=32), ~38.4 (T=128), ~76.8 (T=256), while global mean is 0.
        u = rng.random(size=(batch_size, seq_len))
        pos_drift = rng.random(size=(batch_size, 1)) < 0.5
        # Token mapping: 0 -> -1, 1 -> 0, 2 -> +1
        # Pos drift: P(-1)=0.25, P(0)=0.20, P(+1)=0.55
        # Neg drift: P(-1)=0.55, P(0)=0.20, P(+1)=0.25
        p_neg = np.where(pos_drift, 0.25, 0.55)
        p_zero_cum = p_neg + 0.20
        x = np.where(u < p_neg, 0, np.where(u < p_zero_cum, 1, 2)).astype(np.int64)
        deltas = (x - 1).astype(np.float32)
        y = np.cumsum(deltas, axis=1).astype(np.float32)
        return torch.from_numpy(x), torch.from_numpy(y)

    if task_name == "s3_perm":
        x = rng.integers(0, 2, size=(batch_size, seq_len), dtype=np.int64)
        y = np.empty((batch_size, seq_len), dtype=np.int64)
        state = np.zeros(batch_size, dtype=np.int64)
        for t in range(seq_len):
            state = S3_TRANS[x[:, t], state]
            y[:, t] = state
        return torch.from_numpy(x), torch.from_numpy(y)

    raise ValueError(f"Unknown task: {task_name}")


# ---------------------------------------------------------------------------
# Exact Parallel Associative Scans (verified against sequential loops in pytest)
# ---------------------------------------------------------------------------
def affine_parallel_scan(r: torch.Tensor, u: torch.Tensor, h0: torch.Tensor) -> torch.Tensor:
    """Compute h_t = r_t * h_{t-1} + u_t for t=0..T-1 via exact Hillis-Steele scan.

    Args:
        r: [B, T, D] transition multipliers
        u: [B, T, D] additive inputs
        h0: [B, D] initial state h_{-1}
    Returns:
        h: [B, T, D]
    """
    seq_len = r.shape[1]
    a = r
    b = u
    stride = 1
    while stride < seq_len:
        a_cur = a[:, stride:]
        b_cur = b[:, stride:]
        a_prev = a[:, :-stride]
        b_prev = b[:, :-stride]
        a = torch.cat([a[:, :stride], a_cur * a_prev], dim=1)
        b = torch.cat([b[:, :stride], a_cur * b_prev + b_cur], dim=1)
        stride *= 2
    return a * h0.unsqueeze(1) + b


def quat_mul(p: torch.Tensor, q: torch.Tensor) -> torch.Tensor:
    """Exact Hamilton product p (x) q for tensors of shape [..., 4] = (w, x, y, z)."""
    pw, px, py, pz = p.unbind(-1)
    qw, qx, qy, qz = q.unbind(-1)
    w = pw * qw - px * qx - py * qy - pz * qz
    x = pw * qx + px * qw + py * qz - pz * qy
    y = pw * qy - px * qz + py * qw + pz * qx
    z = pw * qz + px * qy - py * qx + pz * qw
    return torch.stack([w, x, y, z], dim=-1)


def quat_normalize(q: torch.Tensor, eps: float = 1e-8) -> torch.Tensor:
    return q / (q.norm(dim=-1, keepdim=True) + eps)


def quat_parallel_scan(u: torch.Tensor, q0: torch.Tensor) -> torch.Tensor:
    """Compute q_t = u_t (x) q_{t-1} for t=0..T-1 via exact Hillis-Steele prefix product.

    Args:
        u: [B, T, M, 4] unit quaternions
        q0: [B, M, 4] unit initial quaternions
    Returns:
        q: [B, T, M, 4] unit quaternions
    """
    seq_len = u.shape[1]
    p = u
    stride = 1
    while stride < seq_len:
        prod = quat_normalize(quat_mul(p[:, stride:], p[:, :-stride]))
        p = torch.cat([p[:, :stride], prod], dim=1)
        stride *= 2
    return quat_normalize(quat_mul(p, q0.unsqueeze(1)))


def quat_to_so3_6d(q: torch.Tensor) -> torch.Tensor:
    """Exact Spin(3) -> SO(3) 2:1 quadratic projection (first two columns of R(q)).

    Invariant under q -> -q, directly paralleling S(w) -> S(w)^2 for 2D spinors.
    """
    w, x, y, z = q.unbind(-1)
    c1x = 1.0 - 2.0 * (y * y + z * z)
    c1y = 2.0 * (x * y + w * z)
    c1z = 2.0 * (x * z - w * y)
    c2x = 2.0 * (x * y - w * z)
    c2y = 1.0 - 2.0 * (x * x + z * z)
    c2z = 2.0 * (y * z + w * x)
    return torch.stack([c1x, c1y, c1z, c2x, c2y, c2z], dim=-1)


# ---------------------------------------------------------------------------
# 8 Matched-Parameter Recurrent Models
# ---------------------------------------------------------------------------
class BaseStateTracker(nn.Module):
    model_name: str
    state_scalars: int

    def __init__(self, vocab_size: int, n_out: int, d_emb: int, d_feat: int, d_mlp: int):
        super().__init__()
        self.emb = nn.Embedding(vocab_size, d_emb)
        self.head = nn.Sequential(
            nn.Linear(d_feat, d_mlp),
            nn.GELU(),
            nn.Linear(d_mlp, n_out),
        )

    def extract_features(self, e: torch.Tensor) -> torch.Tensor:
        raise NotImplementedError

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        e = self.emb(x)
        feat = self.extract_features(e)
        return self.head(feat)


class RealLinearRNN(BaseStateTracker):
    """A1_real_pos (r in (0, 1)) and A2_real_signed (r in (-1, 1))."""

    def __init__(self, vocab_size: int, n_out: int, signed: bool):
        self.model_name = "A2_real_signed" if signed else "A1_real_pos"
        self.state_scalars = 24
        super().__init__(vocab_size, n_out, d_emb=16, d_feat=24, d_mlp=48)
        self.signed = signed
        self.w_r = nn.Linear(16, 24)
        self.w_u = nn.Linear(16, 24)
        self.h0 = nn.Parameter(torch.ones(24) * 0.5)
        if not signed:
            nn.init.constant_(self.w_r.bias, 2.0)

    def extract_features(self, e: torch.Tensor) -> torch.Tensor:
        r = torch.tanh(self.w_r(e)) if self.signed else torch.sigmoid(self.w_r(e))
        u = self.w_u(e)
        h0 = self.h0.unsqueeze(0).expand(e.shape[0], -1)
        return affine_parallel_scan(r, u, h0)

    def extract_features_sequential(self, e: torch.Tensor) -> torch.Tensor:
        r = torch.tanh(self.w_r(e)) if self.signed else torch.sigmoid(self.w_r(e))
        u = self.w_u(e)
        h = self.h0.unsqueeze(0).expand(e.shape[0], -1)
        outs = []
        for t in range(e.shape[1]):
            h = r[:, t] * h + u[:, t]
            outs.append(h)
        return torch.stack(outs, dim=1)


class WrappedComplexEqBit(BaseStateTracker):
    """B_wrapped_eqbit: 12 unitary wrapped complex oscillators (24 state scalars)."""

    model_name = "B_wrapped_eqbit"
    state_scalars = 24

    def __init__(self, vocab_size: int, n_out: int):
        super().__init__(vocab_size, n_out, d_emb=16, d_feat=24, d_mlp=72)
        self.w_phi = nn.Linear(16, 12)
        z0_init = torch.zeros(12, 2)
        z0_init[:, 0] = 1.0
        self.z0_raw = nn.Parameter(z0_init)

    def extract_features(self, e: torch.Tensor) -> torch.Tensor:
        dphi = self.w_phi(e)  # [B, T, 12]
        z0 = self.z0_raw / (self.z0_raw.norm(dim=-1, keepdim=True) + 1e-8)
        phi0 = torch.atan2(z0[:, 1], z0[:, 0])
        phi = phi0.view(1, 1, -1) + torch.cumsum(dphi, dim=1)
        return torch.cat([torch.cos(phi), torch.sin(phi)], dim=-1)

    def extract_features_sequential(self, e: torch.Tensor) -> torch.Tensor:
        dphi = self.w_phi(e)
        z0 = self.z0_raw / (self.z0_raw.norm(dim=-1, keepdim=True) + 1e-8)
        re = z0[:, 0].unsqueeze(0).expand(e.shape[0], -1)
        im = z0[:, 1].unsqueeze(0).expand(e.shape[0], -1)
        outs = []
        for t in range(e.shape[1]):
            c = torch.cos(dphi[:, t])
            s = torch.sin(dphi[:, t])
            nre = re * c - im * s
            nim = re * s + im * c
            norm = torch.sqrt(nre * nre + nim * nim + 1e-16)
            re, im = nre / norm, nim / norm
            outs.append(torch.cat([re, im], dim=-1))
        return torch.stack(outs, dim=1)


class Sheet2Spinor(BaseStateTracker):
    """C_sheet_2: 12 unwrapped phase accumulators + (cos th, sin th, cos th/2, sin th/2)."""

    model_name = "C_sheet_2"
    state_scalars = 12

    def __init__(self, vocab_size: int, n_out: int):
        super().__init__(vocab_size, n_out, d_emb=16, d_feat=48, d_mlp=38)
        self.w_th = nn.Linear(16, 12)
        self.th0 = nn.Parameter(torch.zeros(12))

    def extract_features(self, e: torch.Tensor) -> torch.Tensor:
        th = self.th0.view(1, 1, -1) + torch.cumsum(self.w_th(e), dim=1)
        th_half = 0.5 * th
        return torch.cat([torch.cos(th), torch.sin(th), torch.cos(th_half), torch.sin(th_half)], dim=-1)


class SheetNCyclic(BaseStateTracker):
    """D_sheet_N: 12 phase accumulators across N in {2, 3, 8} banks + dual cyclic readout."""

    model_name = "D_sheet_N"
    state_scalars = 12

    def __init__(self, vocab_size: int, n_out: int):
        super().__init__(vocab_size, n_out, d_emb=16, d_feat=48, d_mlp=38)
        self.w_th = nn.Linear(16, 12)
        self.th0 = nn.Parameter(torch.zeros(12))
        divisors = torch.tensor([2.0] * 4 + [3.0] * 4 + [8.0] * 4, dtype=torch.float32)
        self.register_buffer("divisors", divisors)

    def extract_features(self, e: torch.Tensor) -> torch.Tensor:
        th = self.th0.view(1, 1, -1) + torch.cumsum(self.w_th(e), dim=1)
        th_sub = th / self.divisors.view(1, 1, -1)
        return torch.cat([torch.cos(th), torch.sin(th), torch.cos(th_sub), torch.sin(th_sub)], dim=-1)


class UnwrappedEMLSheet(BaseStateTracker):
    """E_unwrapped_eml: 12 unwrapped phase + 12 unbounded staircase height scalars."""

    model_name = "E_unwrapped_eml"
    state_scalars = 24

    def __init__(self, vocab_size: int, n_out: int):
        super().__init__(vocab_size, n_out, d_emb=16, d_feat=36, d_mlp=44)
        self.w_th = nn.Linear(16, 12)
        self.w_h = nn.Linear(16, 12)
        self.th0 = nn.Parameter(torch.zeros(12))
        self.h0 = nn.Parameter(torch.zeros(12))

    def extract_features(self, e: torch.Tensor) -> torch.Tensor:
        th = self.th0.view(1, 1, -1) + torch.cumsum(self.w_th(e), dim=1)
        h = self.h0.view(1, 1, -1) + torch.cumsum(self.w_h(e), dim=1)
        return torch.cat([torch.cos(th), torch.sin(th), h], dim=-1)


class SU2SpinorRNN(BaseStateTracker):
    """F_su2_spinor: 6 unit-quaternion Spin(3) ~= SU(2) states (24 scalars)."""

    model_name = "F_su2_spinor"
    state_scalars = 24

    def __init__(self, vocab_size: int, n_out: int):
        super().__init__(vocab_size, n_out, d_emb=16, d_feat=60, d_mlp=28)
        self.n_quats = 6
        self.w_q = nn.Linear(16, self.n_quats * 4)
        nn.init.normal_(self.w_q.weight, mean=0.0, std=0.35)
        with torch.no_grad():
            bias = torch.zeros(self.n_quats, 4)
            bias[:, 0] = 1.0
            self.w_q.bias.copy_(bias.view(-1))
        q0_init = torch.zeros(self.n_quats, 4)
        q0_init[:, 0] = 1.0
        self.q0_raw = nn.Parameter(q0_init)

    def _step_quats(self, e: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        B, T, _ = e.shape
        u = quat_normalize(self.w_q(e).view(B, T, self.n_quats, 4))
        q0 = quat_normalize(self.q0_raw).unsqueeze(0).expand(B, -1, -1)
        return u, q0

    def extract_features(self, e: torch.Tensor) -> torch.Tensor:
        u, q0 = self._step_quats(e)
        q = quat_parallel_scan(u, q0)  # [B, T, 6, 4]
        r6 = quat_to_so3_6d(q)         # [B, T, 6, 6]
        feat = torch.cat([q, r6], dim=-1)
        return feat.flatten(-2)

    def extract_features_sequential(self, e: torch.Tensor) -> torch.Tensor:
        u, q = self._step_quats(e)
        outs = []
        for t in range(e.shape[1]):
            q = quat_normalize(quat_mul(u[:, t], q))
            r6 = quat_to_so3_6d(q)
            outs.append(torch.cat([q, r6], dim=-1).flatten(-2))
        return torch.stack(outs, dim=1)


class GRUControl(BaseStateTracker):
    """G_gru: Standard nonlinear GRU control at matched parameter budget."""

    model_name = "G_gru"
    state_scalars = 16

    def __init__(self, vocab_size: int, n_out: int):
        super().__init__(vocab_size, n_out, d_emb=16, d_feat=16, d_mlp=28)
        self.gru = nn.GRU(input_size=16, hidden_size=16, batch_first=True)
        self.h0 = nn.Parameter(torch.zeros(1, 1, 16))

    def extract_features(self, e: torch.Tensor) -> torch.Tensor:
        h0 = self.h0.expand(1, e.shape[0], -1).contiguous()
        out, _ = self.gru(e, h0)
        return out


MODEL_NAMES = [
    "A1_real_pos",
    "A2_real_signed",
    "B_wrapped_eqbit",
    "C_sheet_2",
    "D_sheet_N",
    "E_unwrapped_eml",
    "F_su2_spinor",
    "G_gru",
]


def build_model(model_name: str, vocab_size: int, n_out: int) -> BaseStateTracker:
    if model_name == "A1_real_pos":
        return RealLinearRNN(vocab_size, n_out, signed=False)
    if model_name == "A2_real_signed":
        return RealLinearRNN(vocab_size, n_out, signed=True)
    if model_name == "B_wrapped_eqbit":
        return WrappedComplexEqBit(vocab_size, n_out)
    if model_name == "C_sheet_2":
        return Sheet2Spinor(vocab_size, n_out)
    if model_name == "D_sheet_N":
        return SheetNCyclic(vocab_size, n_out)
    if model_name == "E_unwrapped_eml":
        return UnwrappedEMLSheet(vocab_size, n_out)
    if model_name == "F_su2_spinor":
        return SU2SpinorRNN(vocab_size, n_out)
    if model_name == "G_gru":
        return GRUControl(vocab_size, n_out)
    raise ValueError(f"Unknown model: {model_name}")


def count_params(model: nn.Module) -> int:
    return sum(p.numel() for p in model.parameters() if p.requires_grad)


def lr_at_step(step: int, total_steps: int, warmup: int, lr_max: float, lr_min: float) -> float:
    if step < warmup:
        return lr_max * float(step + 1) / float(max(1, warmup))
    prog = float(step - warmup) / float(max(1, total_steps - warmup))
    return lr_min + 0.5 * (lr_max - lr_min) * (1.0 + math.cos(math.pi * prog))


@torch.no_grad()
def evaluate_model(
    model: BaseStateTracker,
    task: TaskSpec,
    eval_sets: dict[int, tuple[torch.Tensor, torch.Tensor]],
) -> dict[str, dict[str, float]]:
    model.eval()
    results: dict[str, dict[str, float]] = {}
    for seq_len, (x, y) in eval_sets.items():
        logits = model(x)
        if task.is_regression:
            preds = logits.squeeze(-1)
            err = (preds - y).abs()
            exact = (preds.round() == y).float()
            results[f"T{seq_len}"] = {
                "final_acc_pct": float(exact[:, -1].mean().item() * 100.0),
                "all_acc_pct": float(exact.mean().item() * 100.0),
                "final_mae": float(err[:, -1].mean().item()),
                "all_mae": float(err.mean().item()),
            }
        else:
            pred_cls = logits.argmax(dim=-1)
            correct = (pred_cls == y).float()
            results[f"T{seq_len}"] = {
                "final_acc_pct": float(correct[:, -1].mean().item() * 100.0),
                "all_acc_pct": float(correct.mean().item() * 100.0),
            }
    return results


def train_one(
    model_name: str,
    task: TaskSpec,
    seed: int,
    eval_sets: dict[int, tuple[torch.Tensor, torch.Tensor]],
    steps: int = STEPS,
    batch_size: int = BATCH_SIZE,
) -> dict[str, Any]:
    torch.manual_seed(seed)
    np.random.seed(seed)
    train_rng = np.random.default_rng(seed * 10_000 + abs(hash(task.name)) % 9973)

    model = build_model(model_name, task.vocab_size, task.n_out)
    n_params = count_params(model)
    opt = torch.optim.AdamW(model.parameters(), lr=LR_MAX, weight_decay=0.0)

    t0 = time.perf_counter()
    model.train()
    last_loss = 0.0
    for step in range(steps):
        lr = lr_at_step(step, steps, WARMUP_STEPS, LR_MAX, LR_MIN)
        for pg in opt.param_groups:
            pg["lr"] = lr

        x, y = sample_batch(task.name, batch_size, T_TRAIN, train_rng)
        out = model(x)
        if task.is_regression:
            loss = F.mse_loss(out.squeeze(-1), y)
        else:
            loss = F.cross_entropy(out.reshape(-1, task.n_out), y.reshape(-1))

        opt.zero_grad(set_to_none=True)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), GRAD_CLIP)
        opt.step()
        last_loss = float(loss.item())

    elapsed = time.perf_counter() - t0
    metrics = evaluate_model(model, task, eval_sets)
    return {
        "model": model_name,
        "task": task.name,
        "seed": seed,
        "params": n_params,
        "state_scalars": model.state_scalars,
        "final_train_loss": last_loss,
        "train_seconds": round(elapsed, 3),
        "metrics": metrics,
    }


def evaluate_gates(summary: dict[str, Any]) -> dict[str, Any]:
    """Evaluate the pre-registered G1a, G1b, G2, and G3 decision criteria."""
    def per_seed_acc(task_name: str, model_name: str, t_key: str = "T256") -> list[float]:
        return summary[task_name][model_name][t_key]["per_seed_final_acc_pct"]

    # Gate G1a & G1b: C_sheet_2 and D_sheet_N on modular abelian tasks at T=256
    g1_detail: dict[str, Any] = {}
    g1a_any_pass = False
    g1b_any_pass = False
    for cand, mod_tasks in [("C_sheet_2", ["parity_mod2", "mod8"]), ("D_sheet_N", ["parity_mod2", "mod8", "mod3"])]:
        g1_detail[cand] = {}
        for tname in mod_tasks:
            c_vals = per_seed_acc(tname, cand, "T256")
            vs_a1 = [c - a for c, a in zip(c_vals, per_seed_acc(tname, "A1_real_pos", "T256"))]
            vs_a2 = [c - a for c, a in zip(c_vals, per_seed_acc(tname, "A2_real_signed", "T256"))]
            vs_b = [c - b for c, b in zip(c_vals, per_seed_acc(tname, "B_wrapped_eqbit", "T256"))]
            pass_a1 = all(d >= 5.0 for d in vs_a1)
            pass_a2 = all(d >= 5.0 for d in vs_a2)
            pass_b = all(d >= 5.0 for d in vs_b)
            pass_all = pass_a1 and pass_a2 and pass_b
            if pass_a1 and pass_a2:
                g1a_any_pass = True
            if pass_b:
                g1b_any_pass = True
            g1_detail[cand][tname] = {
                "delta_vs_A1_real_pos": [round(x, 3) for x in vs_a1],
                "delta_vs_A2_real_signed": [round(x, 3) for x in vs_a2],
                "delta_vs_B_wrapped_eqbit": [round(x, 3) for x in vs_b],
                "pass_vs_A1": pass_a1,
                "pass_vs_A2": pass_a2,
                "pass_vs_B_eqbit": pass_b,
                "pass_all_three": pass_all,
            }

    # Gate G2: E_unwrapped_eml on unbounded_count at T=128 and T=256
    e_128 = per_seed_acc("unbounded_count", "E_unwrapped_eml", "T128")
    e_256 = per_seed_acc("unbounded_count", "E_unwrapped_eml", "T256")
    wrapped_models = ["B_wrapped_eqbit", "C_sheet_2", "D_sheet_N", "F_su2_spinor", "G_gru"]
    g2_vs_wrapped = {}
    for wm in wrapped_models:
        diffs = [e - w for e, w in zip(e_256, per_seed_acc("unbounded_count", wm, "T256"))]
        g2_vs_wrapped[wm] = {
            "delta_T256": [round(x, 3) for x in diffs],
            "pass_ge_50pp_3of3": all(d >= 50.0 for d in diffs),
        }
    g2_vs_real = {}
    for rm in ["A1_real_pos", "A2_real_signed"]:
        diffs = [e - r for e, r in zip(e_256, per_seed_acc("unbounded_count", rm, "T256"))]
        g2_vs_real[rm] = {"delta_T256": [round(x, 3) for x in diffs]}
    g2_pass = (
        all(v >= 90.0 for v in e_128)
        and all(v >= 90.0 for v in e_256)
        and all(v["pass_ge_50pp_3of3"] for v in g2_vs_wrapped.values())
    )

    # Gate G3: F_su2_spinor vs ALL 6 abelian models on s3_perm at T=256
    f_256 = per_seed_acc("s3_perm", "F_su2_spinor", "T256")
    abelian_models = [
        "A1_real_pos",
        "A2_real_signed",
        "B_wrapped_eqbit",
        "C_sheet_2",
        "D_sheet_N",
        "E_unwrapped_eml",
    ]
    g3_vs_abelian = {}
    for am in abelian_models:
        diffs = [f - a for f, a in zip(f_256, per_seed_acc("s3_perm", am, "T256"))]
        g3_vs_abelian[am] = {
            "delta_T256": [round(x, 3) for x in diffs],
            "pass_ge_15pp_3of3": all(d >= 15.0 for d in diffs),
        }
    g3_vs_gru = [f - g for f, g in zip(f_256, per_seed_acc("s3_perm", "G_gru", "T256"))]
    g3_pass = (
        all(v > 100.0 / 3.0 for v in f_256)
        and all(v["pass_ge_15pp_3of3"] for v in g3_vs_abelian.values())
    )

    return {
        "G1a_sheet_beats_real_baselines_ge_5pp_3of3": {"pass": g1a_any_pass, "detail": g1_detail},
        "G1b_sheet_beats_B_wrapped_eqbit_ge_5pp_3of3": {"pass": g1b_any_pass, "detail": g1_detail},
        "G2_unwrapped_eml_solves_unbounded_count": {
            "pass": g2_pass,
            "E_T128_per_seed": [round(x, 3) for x in e_128],
            "E_T256_per_seed": [round(x, 3) for x in e_256],
            "vs_wrapped_models": g2_vs_wrapped,
            "vs_real_linear_models": g2_vs_real,
        },
        "G3_su2_spinor_beats_all_abelian_on_s3_ge_15pp_3of3": {
            "pass": g3_pass,
            "F_T256_per_seed": [round(x, 3) for x in f_256],
            "vs_abelian_models": g3_vs_abelian,
            "delta_vs_G_gru_T256": [round(x, 3) for x in g3_vs_gru],
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--steps", type=int, default=STEPS)
    parser.add_argument("--seeds", type=int, nargs="+", default=SEEDS)
    parser.add_argument("--out-json", type=Path, default=OUT_JSON)
    args = parser.parse_args()

    t_start = time.perf_counter()
    print(f"Spinor Cover State-Tracking Kill-Test | steps={args.steps} | seeds={args.seeds}")

    # Build fixed disjoint held-out evaluation sets per task (never seen in training)
    eval_sets_by_task: dict[str, dict[int, tuple[torch.Tensor, torch.Tensor]]] = {}
    for idx, task in enumerate(TASKS):
        eval_rng = np.random.default_rng(900_000 + idx * 100)
        eval_sets_by_task[task.name] = {
            T: sample_batch(task.name, N_EVAL, T, eval_rng) for T in T_EVALS
        }

    runs: list[dict[str, Any]] = []
    for task in TASKS:
        print(f"\n=== {task.family} ({task.name}) ===")
        eval_sets = eval_sets_by_task[task.name]
        for model_name in MODEL_NAMES:
            seed_accs = []
            for seed in args.seeds:
                res = train_one(model_name, task, seed, eval_sets, steps=args.steps)
                runs.append(res)
                seed_accs.append((
                    res["metrics"]["T32"]["final_acc_pct"],
                    res["metrics"]["T128"]["final_acc_pct"],
                    res["metrics"]["T256"]["final_acc_pct"],
                ))
            m32 = np.mean([a[0] for a in seed_accs])
            m128 = np.mean([a[1] for a in seed_accs])
            m256 = np.mean([a[2] for a in seed_accs])
            s256 = np.std([a[2] for a in seed_accs], ddof=0)
            p_cnt = runs[-1]["params"]
            st_cnt = runs[-1]["state_scalars"]
            print(
                f"  {model_name:17s} | params={p_cnt:4d} state={st_cnt:2d} | "
                f"T32={m32:6.2f}%  T128={m128:6.2f}%  T256={m256:6.2f}% +/- {s256:5.2f}%"
            )

    # Aggregate summary
    summary: dict[str, Any] = {}
    for task in TASKS:
        summary[task.name] = {}
        for model_name in MODEL_NAMES:
            mruns = [r for r in runs if r["task"] == task.name and r["model"] == model_name]
            entry: dict[str, Any] = {
                "params": mruns[0]["params"],
                "state_scalars": mruns[0]["state_scalars"],
                "mean_train_seconds": round(float(np.mean([r["train_seconds"] for r in mruns])), 3),
            }
            for T in T_EVALS:
                tk = f"T{T}"
                finals = [r["metrics"][tk]["final_acc_pct"] for r in mruns]
                alls = [r["metrics"][tk]["all_acc_pct"] for r in mruns]
                t_entry: dict[str, Any] = {
                    "final_acc_mean_pct": round(float(np.mean(finals)), 3),
                    "final_acc_std_pct": round(float(np.std(finals, ddof=0)), 3),
                    "per_seed_final_acc_pct": [round(x, 3) for x in finals],
                    "all_acc_mean_pct": round(float(np.mean(alls)), 3),
                }
                if task.is_regression:
                    maes = [r["metrics"][tk]["final_mae"] for r in mruns]
                    t_entry["final_mae_mean"] = round(float(np.mean(maes)), 4)
                    t_entry["final_mae_std"] = round(float(np.std(maes, ddof=0)), 4)
                    t_entry["per_seed_final_mae"] = [round(x, 4) for x in maes]
                entry[tk] = t_entry
            summary[task.name][model_name] = entry

    gates = evaluate_gates(summary)
    total_sec = time.perf_counter() - t_start

    payload = {
        "experiment": "spinor_cover_state_tracking_killtest",
        "date": "2026-12-25",
        "spend_usd": 0.0,
        "torch_version": torch.__version__,
        "config": {
            "seeds": args.seeds,
            "T_train": T_TRAIN,
            "T_evals": T_EVALS,
            "N_eval": N_EVAL,
            "steps": args.steps,
            "batch_size": BATCH_SIZE,
            "lr_max": LR_MAX,
            "lr_min": LR_MIN,
            "warmup_steps": WARMUP_STEPS,
            "weight_decay": 0.0,
            "grad_clip": GRAD_CLIP,
        },
        "total_wall_seconds": round(total_sec, 2),
        "tasks": [t.__dict__ for t in TASKS],
        "models": MODEL_NAMES,
        "summary": summary,
        "gates": gates,
        "runs": runs,
    }
    args.out_json.parent.mkdir(parents=True, exist_ok=True)
    args.out_json.write_text(json.dumps(payload, indent=2) + "\n")
    print(f"\nSaved ledger to {args.out_json} in {total_sec:.1f}s")
    print("GATES:", json.dumps({k: v["pass"] for k, v in gates.items()}, indent=2))


if __name__ == "__main__":
    main()
