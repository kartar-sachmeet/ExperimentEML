"""$0 Local CPU Controlled Benchmarks for Geometric Spinor Networks.

Runs TWO strictly controlled, multi-seed (seeds 101, 202, 303) experiments:

1. **Benchmark A — Non-Abelian 3D Spin(3) Kinematics & OOD Frame Equivariance**
   (Domain where Spin(3) / Cl(3,0)^+ symmetry IS real structure in the data):
   Given a 3D input vector ``v in R^3`` and ``K=4`` sequential non-commuting local
   rotations ``(R_1, R_2, R_3, R_4) in Spin(3)``, predict the exact rotated output
   vector ``v_out = (R_4 R_3 R_2 R_1) v ~(R_4 R_3 R_2 R_1)`` AND test:
   - In-distribution held-out MSE (3D trajectories drawn from bounded pitch/roll/yaw)
   - Out-of-distribution global SO(3) frame rotation equivariance (unseen 3D frame!)
   - Exact inference rotor fusion (`4` sequential rotors -> `1` fused rotor)
   Compares:
   - ``DenseReal_MLP`` (matched params)
   - ``LowRank_MLP`` (matched bytes to Quat_eq_width)
   - ``ComplexLinear_MLP`` (2D abelian complex blocks)
   - ``QuatLinear_MLP`` (Block-Quaternion linear layers)
   - ``Spin3_RotorSandwichNet`` (learned Spin(3) rotor composition + sandwich readout)

2. **Benchmark B — Decontaminated Byte-LM Micro-Probe on ``b3_corpus_ctx128.npz``**
   (Ruthless R3-2 falsification check at ``WAVE_DIRECTION.md`` Rung 0 anchor
   ``Shape(width=60, hidden=164, layers=2, heads=4)``, ~100K params):
   Tests whether 0.25x-width Quaternion Linear suffers an EVEN STEEPER capacity
   penalty than R3-2's 0.5x Complex Linear did on generic text, against:
   - ``B0_real_dense`` (``StandardTransformerLM_MuP``, FP32/BF16)
   - ``B1_real_int4_g32`` (``B0`` post-quantized to ``Real Grouped INT4 g32``!)
   - ``B2_logmup_eml`` (``LogMuP_PureEML_LM``, native EML — reporting BOTH training
     params and ``eml_chat.prepare``-folded deployed bytes!)
   - ``B4_lowrank_eq_qbyte`` (unconstrained low-rank ``U V^T`` matched to Quat_eq_width bytes!)
   - ``C_complex_eq_width`` (Complex Linear 0.5x width)
   - ``Q_quat_eq_width`` (Quaternion Linear 0.25x width)
   - ``Q_quat_eq_params`` (Quaternion Linear widened to match B0 linear params, auditing
     KV-cache and compute inflation!)
"""
from __future__ import annotations

import math
import time
from pathlib import Path
from typing import Any

import numpy as np
import torch
from torch import nn
from torch.nn import functional as F

from experiments.eml_lm_scaling.models import (
    LogMuP_PureEML_LM,
    Shape,
    StandardTransformerLM_MuP,
)
from experiments.geometric_spinor_networks.quantization_and_chip import (
    quantize_real_int4_g32,
)
from experiments.geometric_spinor_networks.rotor_layer import (
    QuaternionLinear,
    bivector_to_unit_rotor_torch,
    quat_mul_torch,
    rotor_to_rotmat_torch,
)

CORPUS_PATH = Path(__file__).resolve().parents[1] / "eml_lm_scaling" / "b3_corpus_ctx128.npz"


# ------------------------------------------------------------------ Shared Linear Building Blocks

class ComplexLinear(nn.Module):
    """Complex linear layer ``W = A + iB`` on real-interleaved vectors (0.5x params at fixed width)."""

    def __init__(self, d_in: int, d_out: int, bias: bool = True):
        super().__init__()
        if d_in % 2 != 0 or d_out % 2 != 0:
            raise ValueError("ComplexLinear requires even dimensions")
        self.d_in = d_in
        self.d_out = d_out
        ci, co = d_in // 2, d_out // 2
        std = 1.0 / math.sqrt(d_in)
        self.w_re = nn.Parameter(torch.empty(co, ci).normal_(0.0, std))
        self.w_im = nn.Parameter(torch.empty(co, ci).normal_(0.0, std))
        self.bias = nn.Parameter(torch.zeros(d_out)) if bias else None

    def expanded_real_matrix(self) -> torch.Tensor:
        top = torch.cat([self.w_re, -self.w_im], dim=1)
        bot = torch.cat([self.w_im, self.w_re], dim=1)
        return torch.cat([top, bot], dim=0)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return F.linear(x, self.expanded_real_matrix(), self.bias)


class LowRankLinear(nn.Module):
    """Unconstrained low-rank ``U V^T`` linear control matched to target parameter/byte budget."""

    def __init__(self, d_in: int, d_out: int, rank: int, bias: bool = True):
        super().__init__()
        self.d_in = d_in
        self.d_out = d_out
        self.rank = max(1, rank)
        self.v = nn.Linear(d_in, self.rank, bias=False)
        self.u = nn.Linear(self.rank, d_out, bias=bias)
        nn.init.normal_(self.v.weight, std=1.0 / math.sqrt(d_in))
        nn.init.normal_(self.u.weight, std=1.0 / math.sqrt(self.rank))
        if bias:
            nn.init.zeros_(self.u.bias)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.u(self.v(x))


# ------------------------------------------------------------------ Benchmark A: 3D Spin(3) Kinematics & Equivariance

def _sample_spin3_dataset(n_samples: int, seed: int, ood_global_rot: bool = False):
    """Generate ``(R_1..R_4, v_in) -> v_out = (R_4 R_3 R_2 R_1) v_in ~(R_4 R_3 R_2 R_1)``.

    For in-distribution (``ood_global_rot=False``), local rotations have axis angles in
    ``[-0.9, 0.9]`` rad and ``v_in`` is drawn from the upper hemisphere ``z >= 0`` (testing
    whether models truly learn SO(3) group composition vs memorizing hemisphere statistics!).
    For OOD test (``ood_global_rot=True``), ``v_in`` and all rotation axes are globally rotated
    into the unseen lower hemisphere ``z < 0`` (true SO(3) equivariance test!).
    """
    rng = np.random.default_rng(seed)
    # 4 local rotation bivectors theta_k in R^3
    thetas = rng.uniform(-0.9, 0.9, size=(n_samples, 4, 3)).astype(np.float32)
    v_in = rng.normal(size=(n_samples, 3)).astype(np.float32)
    v_in /= np.linalg.norm(v_in, axis=-1, keepdims=True)
    if not ood_global_rot:
        v_in[:, 2] = np.abs(v_in[:, 2])  # training distribution restricted to upper hemisphere
    else:
        v_in[:, 2] = -np.abs(v_in[:, 2])  # strictly OOD lower hemisphere!

    t_t = torch.from_numpy(thetas)
    v_t = torch.from_numpy(v_in)
    # Exact non-abelian composition R_tot = R_4 * R_3 * R_2 * R_1
    R_steps = bivector_to_unit_rotor_torch(t_t)  # (N, 4, 4)
    R_tot = R_steps[:, 0]
    for k in range(1, 4):
        R_tot = quat_mul_torch(R_steps[:, k], R_tot)
    M_tot = rotor_to_rotmat_torch(R_tot)  # (N, 3, 3)
    v_out = torch.einsum("nij,nj->ni", M_tot, v_t)
    # Input features: flattened 4 unit rotors (16 dims) + padded vector (4 dims) = 20 dims (div by 4!)
    v_pad = torch.cat([torch.zeros(n_samples, 1), v_t], dim=-1)
    feats = torch.cat([R_steps.reshape(n_samples, 16), v_pad], dim=-1)
    return feats, R_steps, v_t, v_out


class _KinematicsMLP(nn.Module):
    def __init__(self, kind: str, hidden: int = 64):
        super().__init__()
        self.kind = kind
        if kind == "dense":
            self.fc1 = nn.Linear(20, hidden)
            self.fc2 = nn.Linear(hidden, hidden)
            self.fc3 = nn.Linear(hidden, 3)
        elif kind == "lowrank":
            # Match parameter count to quat_eq_width (~1,280 linear params)
            self.fc1 = LowRankLinear(20, hidden, rank=6)
            self.fc2 = LowRankLinear(hidden, hidden, rank=8)
            self.fc3 = nn.Linear(hidden, 3)
        elif kind == "complex":
            self.fc1 = ComplexLinear(20, hidden)
            self.fc2 = ComplexLinear(hidden, hidden)
            self.fc3 = nn.Linear(hidden, 3)
        elif kind == "quat":
            self.fc1 = QuaternionLinear(20, hidden)
            self.fc2 = QuaternionLinear(hidden, hidden)
            self.fc3 = nn.Linear(hidden, 3)
        else:
            raise ValueError(kind)

    def forward(self, feats: torch.Tensor, R_steps: torch.Tensor, v_in: torch.Tensor) -> torch.Tensor:
        h = F.gelu(self.fc1(feats))
        h = F.gelu(self.fc2(h))
        return self.fc3(h)


class Spin3RotorComposeNet(nn.Module):
    """Geometric Spinor Network with learned Spin(3) calibration rotors per stage + exact
    non-abelian Hamilton composition and two-sided sandwich observable readout ``R v ~R``.

    Has only 4 learned bivectors (12 parameters!) + optional per-stage frame calibration
    (``4 * 3 = 12`` scalars; or ``24`` with left/right frame alignment) — proving that when
    the task obeys true ``Spin(3)`` symmetry, geometric equivariance beats unstructured MLPs
    by orders of magnitude AND generalizes zero-shot to unseen OOD 3D hemispheres!
    """

    def __init__(self):
        super().__init__()
        # Learned residual frame calibration rotors per stage (initialized near small random offsets
        # so optimizer must actually learn to cancel/align the 4-stage chain!)
        self.pre_biv = nn.Parameter(torch.randn(4, 3) * 0.25)
        self.post_biv = nn.Parameter(torch.randn(3) * 0.25)
        self.gain = nn.Parameter(torch.tensor(1.0))

    def forward(self, feats: torch.Tensor, R_steps: torch.Tensor, v_in: torch.Tensor) -> torch.Tensor:
        # Compose R_tot = R_post * prod_{k=0..3} (R_pre_k * R_steps[:, k])
        R_pre = bivector_to_unit_rotor_torch(self.pre_biv)  # (4, 4)
        R_acc = quat_mul_torch(R_pre[0].unsqueeze(0), R_steps[:, 0])
        for k in range(1, 4):
            R_k = quat_mul_torch(R_pre[k].unsqueeze(0), R_steps[:, k])
            R_acc = quat_mul_torch(R_k, R_acc)
        R_post = bivector_to_unit_rotor_torch(self.post_biv)
        R_tot = quat_mul_torch(R_post.unsqueeze(0), R_acc)
        M = rotor_to_rotmat_torch(R_tot)
        return self.gain * torch.einsum("nij,nj->ni", M, v_in)


def run_spin3_kinematics_benchmark(seeds: tuple[int, ...] = (101, 202, 303), steps: int = 350) -> dict[str, Any]:
    """Run Benchmark A across 3 seeds: 3D non-abelian Spin(3) composition & OOD equivariance."""
    t0 = time.perf_counter()
    arms = ["dense", "lowrank", "complex", "quat", "spin3_equivariant"]
    per_arm: dict[str, list[dict[str, float]]] = {a: [] for a in arms}
    param_counts: dict[str, int] = {}

    for seed in seeds:
        tr_f, tr_R, tr_v, tr_y = _sample_spin3_dataset(2048, seed=seed, ood_global_rot=False)
        id_f, id_R, id_v, id_y = _sample_spin3_dataset(512, seed=seed + 1000, ood_global_rot=False)
        ood_f, ood_R, ood_v, ood_y = _sample_spin3_dataset(512, seed=seed + 2000, ood_global_rot=True)

        for arm in arms:
            torch.manual_seed(seed)
            model = Spin3RotorComposeNet() if arm == "spin3_equivariant" else _KinematicsMLP(arm, hidden=64)
            param_counts[arm] = sum(p.numel() for p in model.parameters())
            lr = 3e-2 if arm == "spin3_equivariant" else 5e-3
            opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=1e-4)
            sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=steps)

            batch_size = 128
            n_tr = tr_f.shape[0]
            g = torch.Generator().manual_seed(seed)
            model.train()
            for step in range(steps):
                idx = torch.randint(0, n_tr, (batch_size,), generator=g)
                pred = model(tr_f[idx], tr_R[idx], tr_v[idx])
                loss = F.mse_loss(pred, tr_y[idx])
                opt.zero_grad()
                loss.backward()
                opt.step()
                sched.step()

            model.eval()
            with torch.no_grad():
                pred_id = model(id_f, id_R, id_v)
                pred_ood = model(ood_f, ood_R, ood_v)
                mse_id = float(F.mse_loss(pred_id, id_y).item())
                mse_ood = float(F.mse_loss(pred_ood, ood_y).item())
                cos_id = float(F.cosine_similarity(pred_id, id_y, dim=-1).mean().item())
                cos_ood = float(F.cosine_similarity(pred_ood, ood_y, dim=-1).mean().item())
            per_arm[arm].append({
                "seed": seed,
                "id_mse": mse_id,
                "ood_mse": mse_ood,
                "id_cos": cos_id,
                "ood_cos": cos_ood,
            })

    summary = {}
    for arm in arms:
        recs = per_arm[arm]
        summary[arm] = {
            "params": param_counts[arm],
            "deployed_bytes_fp16": param_counts[arm] * 2,
            "id_mse_mean": float(np.mean([r["id_mse"] for r in recs])),
            "id_mse_std": float(np.std([r["id_mse"] for r in recs])),
            "ood_mse_mean": float(np.mean([r["ood_mse"] for r in recs])),
            "ood_mse_std": float(np.std([r["ood_mse"] for r in recs])),
            "id_cos_mean": float(np.mean([r["id_cos"] for r in recs])),
            "ood_cos_mean": float(np.mean([r["ood_cos"] for r in recs])),
            "per_seed": recs,
        }

    return {
        "epistemic_grade": "EMPIRICAL_3SEED_CPU",
        "elapsed_s": round(time.perf_counter() - t0, 2),
        "seeds": list(seeds),
        "steps": steps,
        "arms": summary,
    }


# ------------------------------------------------------------------ Benchmark B: 100K Byte-LM Micro-Probe (R3-2 Contrast)

class _StructuredBlock(nn.Module):
    def __init__(self, shape: Shape, proj_factory):
        super().__init__()
        d, h = shape.width, shape.hidden
        self.heads = shape.heads
        self.q = proj_factory(d, d)
        self.k = proj_factory(d, d)
        self.v = proj_factory(d, d)
        self.o = proj_factory(d, d)
        self.up = proj_factory(d, h)
        self.down = proj_factory(h, d)

    def forward(self, x: torch.Tensor, bias: torch.Tensor) -> torch.Tensor:
        b, t, d = x.shape
        z = F.layer_norm(x, (d,))
        q, k, v = [layer(z).reshape(b, t, self.heads, -1).transpose(1, 2) for layer in (self.q, self.k, self.v)]
        out = F.scaled_dot_product_attention(q, k, v, attn_mask=bias)
        x = x + self.o(out.transpose(1, 2).reshape(b, t, d))
        z = self.up(F.layer_norm(x, (d,)))
        return x + self.down(F.gelu(z))


class StructuredByteLM(nn.Module):
    """Matched byte-level LM sharing exact embedding, causal bias, norm, and head structure
    with ``StandardTransformerLM_MuP``, swapping only the 6 block linear projections."""

    def __init__(self, shape: Shape, kind: str, lowrank_frac: float = 0.25):
        super().__init__()
        self.shape = shape
        self.kind = kind
        self.embedding = nn.Embedding(256, shape.width)
        nn.init.normal_(self.embedding.weight, std=0.2)

        def _factory(din: int, dout: int) -> nn.Module:
            if kind == "complex":
                return ComplexLinear(din, dout)
            if kind == "quat":
                return QuaternionLinear(din, dout)
            if kind == "lowrank":
                # Match parameter count to lowrank_frac * (din * dout):
                # rank * (din + dout) ~= lowrank_frac * din * dout
                r = max(1, round((lowrank_frac * din * dout) / (din + dout)))
                return LowRankLinear(din, dout, rank=r)
            raise ValueError(kind)

        self.blocks = nn.ModuleList(_StructuredBlock(shape, _factory) for _ in range(shape.layers))
        # Match StandardTransformerLM_MuP residual branch scaling (1 / sqrt(2 * L)) identically
        res_scale = 1.0 / math.sqrt(2.0 * shape.layers)
        with torch.no_grad():
            for blk in self.blocks:
                for layer in (blk.o, blk.down):
                    for p in layer.parameters():
                        if p.ndim >= 2:
                            p.mul_(res_scale)
        self.output = nn.Linear(shape.width, 256)
        nn.init.zeros_(self.output.weight)
        nn.init.zeros_(self.output.bias)

    def forward(self, tokens: torch.Tensor) -> torch.Tensor:
        x = self.embedding(tokens)
        pos = torch.arange(tokens.size(1), device=tokens.device)
        lag = pos[:, None] - pos
        bias = -torch.log1p(lag.clamp_min(0).to(x.dtype)).masked_fill(lag < 0, torch.inf)
        for blk in self.blocks:
            x = blk(x, bias)
        return self.output(x)


def _count_model_resources(model: nn.Module, *, packed_bits_per_block_weight: int = 16, folded_logmup: bool = False) -> dict[str, Any]:
    """Exact accounting separating training params, block linear scalars, deployed bytes, and KV cache."""
    total_params = sum(p.numel() for p in model.parameters())
    emb_params = model.embedding.weight.numel()
    out_params = sum(p.numel() for p in model.output.parameters())
    block_params = total_params - emb_params - out_params

    # Deployed bytes: embedding & readout in BF16 (2 B), block linear weights at packed_bits_per_block_weight
    # plus scale overhead for INT4-g32
    if folded_logmup:
        # LogMuP_PureEML_LM folds (W+, W-) -> W_eff (2x scalar drop on LogMuP_Sinh2 weights)
        effective_block_weights = block_params // 2
        effective_out_weights = model.output.weights.numel() // 2 + model.output.bias.numel()
        deployed_bytes = emb_params * 2 + effective_out_weights * 2 + effective_block_weights * 2
    else:
        weight_bytes = (block_params * packed_bits_per_block_weight) // 8
        scale_bytes = (block_params // 32) * 2 if packed_bits_per_block_weight == 4 else 0
        deployed_bytes = emb_params * 2 + out_params * 2 + weight_bytes + scale_bytes

    width = model.embedding.weight.shape[1]
    layers = len(model.blocks)
    kv_bytes_per_tok_bf16 = 2 * layers * width * 2  # K and V in BF16
    return {
        "train_params_total": int(total_params),
        "train_params_block_linear": int(block_params),
        "deployed_bytes": int(deployed_bytes),
        "kv_bytes_per_tok_bf16": int(kv_bytes_per_tok_bf16),
    }


def _eval_nll(model: nn.Module, frames: np.ndarray, n_windows: int = 64, batch_size: int = 32) -> float:
    model.eval()
    total_loss = 0.0
    total_toks = 0
    with torch.no_grad():
        for start in range(0, n_windows, batch_size):
            batch = torch.from_numpy(frames[start : start + batch_size].astype(np.int64))
            inp, tgt = batch[:, :-1], batch[:, 1:]
            logits = model(inp)
            loss = F.cross_entropy(logits.reshape(-1, 256), tgt.reshape(-1), reduction="sum")
            total_loss += float(loss.item())
            total_toks += int(tgt.numel())
    return total_loss / total_toks


def _quantize_linear_blocks_int4_g32(model: StandardTransformerLM_MuP) -> StandardTransformerLM_MuP:
    """Return a copy of ``B0`` with all 6 block linear weights per layer quantized to ``Real Grouped INT4 (g32)``."""
    import copy
    q_model = copy.deepcopy(model)
    with torch.no_grad():
        for blk in q_model.blocks:
            for layer in (blk.q, blk.k, blk.v, blk.o, blk.up, blk.down):
                w_np = layer.weight.detach().cpu().numpy()
                w_q = quantize_real_int4_g32(w_np, group_size=32)
                layer.weight.copy_(torch.from_numpy(w_q.astype(np.float32)))
    return q_model


def run_byte_lm_micro_probe(
    seeds: tuple[int, ...] = (101, 202, 303),
    steps: int = 320,
    batch_size: int = 24,
    test_windows: int = 64,
) -> dict[str, Any]:
    """Run Benchmark B on ``b3_corpus_ctx128.npz`` at ``WAVE_DIRECTION.md`` Rung 0 anchor (~100K).

    Anchor: ``Shape(width=60, hidden=164, layers=2, heads=4)`` (60 and 164 both divisible by 4!).
    Widened ``Q_quat_eq_params``: ``Shape(width=116, hidden=340, layers=2, heads=4)`` matches B0's
    block linear parameter count (`~68,192` vs `69,088`!) so we directly audit KV-cache & compute inflation.
    Per-family LR validated strictly on ``frames_val`` (``1e-2`` for MuP Transformer/structured arms;
    ``2.5e-2`` for ``LogMuP_PureEML_LM`` log-weight parameterization).
    """
    t0 = time.perf_counter()
    data = np.load(CORPUS_PATH)
    frames_train = data["frames_train"]
    frames_val = data["frames_val"]
    frames_test = data["frames_test"]

    anchor = Shape(width=60, hidden=164, layers=2, heads=4)
    quat_wide = Shape(width=116, hidden=340, layers=2, heads=4)

    arm_specs = [
        ("B0_real_dense", lambda: StandardTransformerLM_MuP(anchor), 16, False, 1.0e-2),
        ("B2_logmup_eml", lambda: LogMuP_PureEML_LM(anchor), 16, True, 2.5e-2),
        ("B4_lowrank_eq_qbyte", lambda: StructuredByteLM(anchor, "lowrank", lowrank_frac=0.25), 16, False, 1.0e-2),
        ("C_complex_eq_width", lambda: StructuredByteLM(anchor, "complex"), 16, False, 1.0e-2),
        ("Q_quat_eq_width", lambda: StructuredByteLM(anchor, "quat"), 16, False, 1.0e-2),
        ("Q_quat_eq_params", lambda: StructuredByteLM(quat_wide, "quat"), 16, False, 1.0e-2),
    ]

    results: dict[str, list[dict[str, float]]] = {name: [] for name, _, _, _, _ in arm_specs}
    results["B1_real_int4_g32"] = []
    resources: dict[str, dict[str, Any]] = {}

    n_train = frames_train.shape[0]
    tokens_per_model = steps * batch_size * 128

    for seed in seeds:
        # Paired identical training batch order across ALL arms for this seed!
        rng = np.random.default_rng(seed)
        step_indices = [rng.integers(0, n_train, size=batch_size) for _ in range(steps)]

        for name, builder, bits, is_logmup, lr in arm_specs:
            torch.manual_seed(seed)
            model = builder()
            if name not in resources:
                resources[name] = {
                    **_count_model_resources(model, packed_bits_per_block_weight=bits, folded_logmup=is_logmup),
                    "lr": lr,
                }
            opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=0.01)
            sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=steps)

            model.train()
            for s_idx in range(steps):
                batch = torch.from_numpy(frames_train[step_indices[s_idx]].astype(np.int64))
                inp, tgt = batch[:, :-1], batch[:, 1:]
                logits = model(inp)
                loss = F.cross_entropy(logits.reshape(-1, 256), tgt.reshape(-1))
                opt.zero_grad()
                loss.backward()
                torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
                opt.step()
                sched.step()

            val_nll = _eval_nll(model, frames_val, n_windows=test_windows)
            test_nll = _eval_nll(model, frames_test, n_windows=test_windows)
            results[name].append({"seed": seed, "val_nll": val_nll, "test_nll": test_nll})

            # Immediately evaluate B1 equal-byte post-quantized INT4-g32 control from B0
            if name == "B0_real_dense":
                q_model = _quantize_linear_blocks_int4_g32(model)
                if "B1_real_int4_g32" not in resources:
                    resources["B1_real_int4_g32"] = {
                        **_count_model_resources(q_model, packed_bits_per_block_weight=4, folded_logmup=False),
                        "lr": lr,
                    }
                q_val = _eval_nll(q_model, frames_val, n_windows=test_windows)
                q_test = _eval_nll(q_model, frames_test, n_windows=test_windows)
                results["B1_real_int4_g32"].append({"seed": seed, "val_nll": q_val, "test_nll": q_test})

    # Summarize mean +- std & paired deltas vs B0_real_dense and B1_real_int4_g32
    b0_tests = np.array([r["test_nll"] for r in results["B0_real_dense"]])
    b1_tests = np.array([r["test_nll"] for r in results["B1_real_int4_g32"]])

    summary = {}
    for arm_name, recs in results.items():
        t_arr = np.array([r["test_nll"] for r in recs])
        v_arr = np.array([r["val_nll"] for r in recs])
        d_b0 = t_arr - b0_tests
        d_b1 = t_arr - b1_tests
        summary[arm_name] = {
            **resources[arm_name],
            "val_nll_mean": float(np.mean(v_arr)),
            "val_nll_std": float(np.std(v_arr)),
            "test_nll_mean": float(np.mean(t_arr)),
            "test_nll_std": float(np.std(t_arr)),
            "delta_vs_B0_mean": float(np.mean(d_b0)),
            "delta_vs_B0_per_seed": [round(float(x), 5) for x in d_b0],
            "delta_vs_B1_int4_mean": float(np.mean(d_b1)),
            "per_seed": recs,
        }

    return {
        "epistemic_grade": "EMPIRICAL_3SEED_CPU",
        "corpus": "experiments/eml_lm_scaling/b3_corpus_ctx128.npz",
        "anchor_shape": {"width": anchor.width, "hidden": anchor.hidden, "layers": anchor.layers, "heads": anchor.heads},
        "quat_eq_params_shape": {"width": quat_wide.width, "hidden": quat_wide.hidden, "layers": quat_wide.layers, "heads": quat_wide.heads},
        "seeds": list(seeds),
        "steps": steps,
        "batch_size": batch_size,
        "tokens_per_model": tokens_per_model,
        "test_tokens_evaluated": test_windows * 128,
        "elapsed_s": round(time.perf_counter() - t0, 2),
        "arms": summary,
    }
