"""Model architectures for the Memory-vs-GRU Kill-Test (Step 2) and Bonus A_5 Geometry Check.

Step 2 Learned Arms (5 learned + Exact Dictionary Oracle in dataset.py):
  1. hard_bypass_gdn: Factorized GDN with learned binary no-op gate g_t in {0, 1}
                      (STE threshold at 0.5 during training, exact hard {0, 1} at eval).
  2. soft_gdn:        Published factorized Gated Delta Rule (arXiv:2412.06464), no bypass.
  3. deltaproduct_2:  2-Factor DeltaProduct (arXiv:2502.10297), 2 sequential generalized
                      Householder delta factors per token (eta in (0, 2)).
  4. gru:             Standard PyTorch nn.GRU (Track A equal-param; Track B equal-state).
  5. b5:              Real diagonal selective decay h_t = gamma_t * h_{t-1} + (1 - gamma_t) * b_t
                      (Track A equal-param; Track B equal-state).

All learned arms share:
  - Identical token embedding nn.Embedding(vocab_size, d_emb)
  - Identical final-step readout protocol: LayerNorm(d_out) -> Linear(d_out, 2)
  - Final-answer-only cross-entropy loss.

Bonus A_5 Geometry Arms (prefix state classification, 60 classes):
  - F_su2_spinor_M_reset: Continuous unit-quaternion Spin(3) + pointed reset monoid
                          M_reset = Spin(3) x {0, 1} + full 2-column quat_to_so3_6d readout
                          (strictly associative O(log T) Blelloch/Hillis-Steele parallel scan).
  - A5_gru:               Standard nn.GRU control (matched params).
  - A5_soft_gdn:          Published factorized Soft GDN control (matched params).
"""
from __future__ import annotations

import torch
import torch.nn as nn
import torch.nn.functional as F

from experiments.memory_vs_gru_killtest.dataset import RegimeSpec


def safe_normalize(x: torch.Tensor, eps: float = 1e-6) -> torch.Tensor:
    """Unit-normalize along last dim, mapping near-zero vectors cleanly to zero (no NaN)."""
    norm = torch.linalg.vector_norm(x, dim=-1, keepdim=True)
    return torch.where(norm > eps, x / norm.clamp_min(eps), torch.zeros_like(x))


def count_params(model: nn.Module) -> int:
    return sum(p.numel() for p in model.parameters() if p.requires_grad)


# ---------------------------------------------------------------------------
# Base class for Step 2 (shared embedding + shared final-token readout)
# ---------------------------------------------------------------------------
class BaseMemoryModel(nn.Module):
    arm_name: str
    state_scalars: int

    def __init__(self, vocab_size: int, d_emb: int, d_readout: int, n_classes: int = 2):
        super().__init__()
        self.vocab_size = vocab_size
        self.d_emb = d_emb
        self.emb = nn.Embedding(vocab_size, d_emb)
        self.readout = nn.Sequential(
            nn.LayerNorm(d_readout),
            nn.Linear(d_readout, n_classes),
        )

    @property
    def state_bytes_bf16(self) -> int:
        return 2 * self.state_scalars

    def extract_final_feature(self, e: torch.Tensor) -> torch.Tensor:
        raise NotImplementedError

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        e = self.emb(x)
        feat = self.extract_final_feature(e)
        return self.readout(feat)


# ---------------------------------------------------------------------------
# Arm 1 & Arm 2: Factorized Gated DeltaNet (Hard-Bypass STE vs Soft)
# ---------------------------------------------------------------------------
class FactorizedGDN(BaseMemoryModel):
    def __init__(
        self,
        vocab_size: int,
        d_emb: int,
        n_heads: int,
        d_head: int,
        hard_bypass: bool,
    ):
        self.arm_name = "hard_bypass_gdn" if hard_bypass else "soft_gdn"
        self.n_heads = n_heads
        self.d_head = d_head
        self.hard_bypass = hard_bypass
        self.state_scalars = n_heads * d_head * d_head
        d_total = n_heads * d_head
        super().__init__(vocab_size=vocab_size, d_emb=d_emb, d_readout=d_total)

        self.w_k = nn.Linear(d_emb, d_total)
        self.w_v = nn.Linear(d_emb, d_total)
        self.w_q = nn.Linear(d_emb, d_total)
        self.w_gamma = nn.Linear(d_emb, n_heads)
        self.w_eta = nn.Linear(d_emb, n_heads)
        nn.init.constant_(self.w_gamma.bias, 2.0)  # gentle initial retention (~0.88)
        nn.init.constant_(self.w_eta.bias, 0.0)

        if hard_bypass:
            self.w_g = nn.Linear(d_emb, n_heads)
            nn.init.constant_(self.w_g.bias, 0.5)  # start slightly open so grads flow on step 0
        else:
            self.w_g = None

    def _compute_gates_and_kvq(
        self, e: torch.Tensor
    ) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor, torch.Tensor, torch.Tensor, torch.Tensor | None]:
        B, T, _ = e.shape
        H, D = self.n_heads, self.d_head
        k = safe_normalize(self.w_k(e).view(B, T, H, D)).transpose(1, 2).reshape(B * H, T, D)
        v = self.w_v(e).view(B, T, H, D).transpose(1, 2).reshape(B * H, T, D)
        q = safe_normalize(self.w_q(e).view(B, T, H, D)).transpose(1, 2).reshape(B * H, T, D)
        gamma = torch.sigmoid(self.w_gamma(e)).transpose(1, 2).reshape(B * H, T, 1)
        eta = torch.sigmoid(self.w_eta(e)).transpose(1, 2).reshape(B * H, T, 1)
        if self.hard_bypass and self.w_g is not None:
            g_prob = torch.sigmoid(self.w_g(e)).transpose(1, 2).reshape(B * H, T, 1)
            g_hard = (g_prob >= 0.5).to(g_prob.dtype)
            g = (g_hard - g_prob.detach() + g_prob) if self.training else g_hard
        else:
            g = None
        return k, v, q, gamma, eta, g

    def extract_final_feature(self, e: torch.Tensor) -> torch.Tensor:
        B, T, _ = e.shape
        H, D = self.n_heads, self.d_head
        k, v, q, gamma, eta, g = self._compute_gates_and_kvq(e)

        S = e.new_zeros(B * H, D, D)
        if g is not None:
            # Exact algebraic equivalence:
            #   (1 - g) S + g [gamma S + eta (v - gamma S k) k^T]
            # = (1 - g + g*gamma) S + (g*eta) (v - gamma S k) k^T
            a = (1.0 - g + g * gamma).unsqueeze(-1)  # [BH, T, 1, 1]
            b = g * eta                              # [BH, T, 1]
            for t in range(T):
                kt = k[:, t]
                sk = torch.bmm(S, kt.unsqueeze(-1)).squeeze(-1)
                delta = (v[:, t] - gamma[:, t] * sk) * b[:, t]
                S = torch.baddbmm(S * a[:, t], delta.unsqueeze(-1), kt.unsqueeze(-2))
        else:
            gamma_4d = gamma.unsqueeze(-1)
            for t in range(T):
                kt = k[:, t]
                sk = torch.bmm(S, kt.unsqueeze(-1)).squeeze(-1)
                delta = (v[:, t] - gamma[:, t] * sk) * eta[:, t]
                S = torch.baddbmm(S * gamma_4d[:, t], delta.unsqueeze(-1), kt.unsqueeze(-2))

        out = torch.bmm(S, q[:, -1].unsqueeze(-1)).squeeze(-1)  # [BH, D]
        return out.view(B, H * D)

    def extract_all_features(self, e: torch.Tensor) -> torch.Tensor:
        """Used for prefix-supervised A_5 diagnostic."""
        B, T, _ = e.shape
        H, D = self.n_heads, self.d_head
        k, v, q, gamma, eta, g = self._compute_gates_and_kvq(e)
        S = e.new_zeros(B * H, D, D)
        outs = []
        gamma_4d = gamma.unsqueeze(-1)
        for t in range(T):
            kt = k[:, t]
            sk = torch.bmm(S, kt.unsqueeze(-1)).squeeze(-1)
            if g is not None:
                a_t = (1.0 - g[:, t] + g[:, t] * gamma[:, t]).unsqueeze(-1)
                delta = (v[:, t] - gamma[:, t] * sk) * (g[:, t] * eta[:, t])
                S = torch.baddbmm(S * a_t, delta.unsqueeze(-1), kt.unsqueeze(-2))
            else:
                delta = (v[:, t] - gamma[:, t] * sk) * eta[:, t]
                S = torch.baddbmm(S * gamma_4d[:, t], delta.unsqueeze(-1), kt.unsqueeze(-2))
            ot = torch.bmm(S, q[:, t].unsqueeze(-1)).squeeze(-1)
            outs.append(ot.view(B, H * D))
        return torch.stack(outs, dim=1)


# ---------------------------------------------------------------------------
# Arm 3: 2-Factor DeltaProduct (arXiv:2502.10297)
# ---------------------------------------------------------------------------
class TwoFactorDeltaProduct(BaseMemoryModel):
    """2 sequential generalized Householder delta factors per token (eta_1, eta_2 in (0, 2))."""

    arm_name = "deltaproduct_2"

    def __init__(self, vocab_size: int, d_emb: int, n_heads: int, d_head: int):
        self.n_heads = n_heads
        self.d_head = d_head
        self.state_scalars = n_heads * d_head * d_head
        d_total = n_heads * d_head
        super().__init__(vocab_size=vocab_size, d_emb=d_emb, d_readout=d_total)

        self.w_k1 = nn.Linear(d_emb, d_total)
        self.w_v1 = nn.Linear(d_emb, d_total)
        self.w_k2 = nn.Linear(d_emb, d_total)
        self.w_v2 = nn.Linear(d_emb, d_total)
        self.w_q = nn.Linear(d_emb, d_total)
        self.w_gamma = nn.Linear(d_emb, n_heads)
        self.w_eta1 = nn.Linear(d_emb, n_heads)
        self.w_eta2 = nn.Linear(d_emb, n_heads)
        nn.init.constant_(self.w_gamma.bias, 2.0)
        nn.init.constant_(self.w_eta1.bias, 0.0)
        nn.init.constant_(self.w_eta2.bias, 0.0)

    def extract_final_feature(self, e: torch.Tensor) -> torch.Tensor:
        B, T, _ = e.shape
        H, D = self.n_heads, self.d_head
        k1 = safe_normalize(self.w_k1(e).view(B, T, H, D)).transpose(1, 2).reshape(B * H, T, D)
        v1 = self.w_v1(e).view(B, T, H, D).transpose(1, 2).reshape(B * H, T, D)
        k2 = safe_normalize(self.w_k2(e).view(B, T, H, D)).transpose(1, 2).reshape(B * H, T, D)
        v2 = self.w_v2(e).view(B, T, H, D).transpose(1, 2).reshape(B * H, T, D)
        q = safe_normalize(self.w_q(e).view(B, T, H, D)).transpose(1, 2).reshape(B * H, T, D)

        gamma = torch.sigmoid(self.w_gamma(e)).transpose(1, 2).reshape(B * H, T, 1)
        gamma_4d = gamma.unsqueeze(-1)
        # Generalized Householder step size eta in (0, 2)
        eta1 = 2.0 * torch.sigmoid(self.w_eta1(e)).transpose(1, 2).reshape(B * H, T, 1)
        eta2 = 2.0 * torch.sigmoid(self.w_eta2(e)).transpose(1, 2).reshape(B * H, T, 1)

        S = e.new_zeros(B * H, D, D)
        for t in range(T):
            # Factor 1 with decay gamma_t
            k1t = k1[:, t]
            sk1 = torch.bmm(S, k1t.unsqueeze(-1)).squeeze(-1)
            d1 = (v1[:, t] - gamma[:, t] * sk1) * eta1[:, t]
            S = torch.baddbmm(S * gamma_4d[:, t], d1.unsqueeze(-1), k1t.unsqueeze(-2))

            # Factor 2 (pure generalized Householder update on intermediate state)
            k2t = k2[:, t]
            sk2 = torch.bmm(S, k2t.unsqueeze(-1)).squeeze(-1)
            d2 = (v2[:, t] - sk2) * eta2[:, t]
            S = torch.baddbmm(S, d2.unsqueeze(-1), k2t.unsqueeze(-2))

        out = torch.bmm(S, q[:, -1].unsqueeze(-1)).squeeze(-1)
        return out.view(B, H * D)


# ---------------------------------------------------------------------------
# Arm 4: Standard PyTorch GRU (single-head or multi-head for exact 2,048 B state)
# ---------------------------------------------------------------------------
class GRUBaseline(BaseMemoryModel):
    arm_name = "gru"

    def __init__(self, vocab_size: int, d_emb: int, hidden_size: int, n_groups: int = 1):
        self.hidden_size = hidden_size
        self.n_groups = n_groups
        self.state_scalars = hidden_size * n_groups
        super().__init__(vocab_size=vocab_size, d_emb=d_emb, d_readout=self.state_scalars)
        self.grus = nn.ModuleList(
            [nn.GRU(input_size=d_emb, hidden_size=hidden_size, batch_first=True) for _ in range(n_groups)]
        )

    def extract_final_feature(self, e: torch.Tensor) -> torch.Tensor:
        if self.n_groups == 1:
            out, _ = self.grus[0](e)
            return out[:, -1]
        outs = [g(e)[0][:, -1] for g in self.grus]
        return torch.cat(outs, dim=-1)


# ---------------------------------------------------------------------------
# Arm 5: B5 Real Diagonal Selective Decay (h_t = gamma_t * h_{t-1} + (1 - gamma_t) * b_t)
# ---------------------------------------------------------------------------
class B5SelectiveDecay(BaseMemoryModel):
    arm_name = "b5"

    def __init__(self, vocab_size: int, d_emb: int, state_dim: int):
        self.state_dim = state_dim
        self.state_scalars = state_dim
        super().__init__(vocab_size=vocab_size, d_emb=d_emb, d_readout=state_dim)
        self.w_gamma = nn.Linear(d_emb, state_dim)
        self.w_b = nn.Linear(d_emb, state_dim)
        nn.init.constant_(self.w_gamma.bias, 2.0)

    def extract_final_feature(self, e: torch.Tensor) -> torch.Tensor:
        B, T, _ = e.shape
        gamma = torch.sigmoid(self.w_gamma(e))  # [B, T, D]
        u = (1.0 - gamma) * self.w_b(e)         # [B, T, D]
        h = e.new_zeros(B, self.state_dim)
        for t in range(T):
            h = gamma[:, t] * h + u[:, t]
        return h


# ---------------------------------------------------------------------------
# Factory matching exact Track A (equal-param <50K) and Track B (equal-state)
# ---------------------------------------------------------------------------
def build_step2_model(regime: RegimeSpec, track: str, arm: str) -> BaseMemoryModel:
    """Build one of the 5 learned Step 2 arms for the requested regime and budget track.

    Tracks:
      - 'track_a_equal_param': match GRU and B5 closest in parameter count to Hard-Bypass GDN (<50K).
      - 'track_b_equal_state': match GRU and B5 exact BF16 state bytes to GDN (param cap lifted).
          * K2 (4x16 GDN = 1,024 scalars = 2,048 B BF16):
              - GRU: 4 parallel 1-layer nn.GRU(64, 256) -> exact 1,024 scalars (2,048 B BF16, ~1.0M params)
              - B5:  state_dim = 1,024 -> exact 1,024 scalars (2,048 B BF16, ~138K params)
          * K12 (2x8 GDN = 128 scalars = 256 B BF16):
              - GRU: single dense 1-layer nn.GRU(64, 128) -> exact 128 scalars (256 B BF16, ~79K params)
              - B5:  state_dim = 128 -> exact 128 scalars (256 B BF16, ~21K params)
    """
    v = regime.vocab_size
    d_emb = regime.d_emb
    H, D = regime.n_heads, regime.d_head

    if arm == "hard_bypass_gdn":
        return FactorizedGDN(v, d_emb, H, D, hard_bypass=True)
    if arm == "soft_gdn":
        return FactorizedGDN(v, d_emb, H, D, hard_bypass=False)
    if arm == "deltaproduct_2":
        return TwoFactorDeltaProduct(v, d_emb, H, D)

    if arm == "gru":
        if track == "track_a_equal_param":
            h = 42 if regime.k_active == 2 else 15
            return GRUBaseline(v, d_emb, hidden_size=h, n_groups=1)
        if track == "track_b_equal_state":
            if regime.k_active == 2:
                return GRUBaseline(v, d_emb, hidden_size=256, n_groups=4)
            return GRUBaseline(v, d_emb, hidden_size=128, n_groups=1)
        raise ValueError(f"Unknown track: {track}")

    if arm == "b5":
        if track == "track_a_equal_param":
            d_s = 101 if regime.k_active == 2 else 27
            return B5SelectiveDecay(v, d_emb, state_dim=d_s)
        if track == "track_b_equal_state":
            return B5SelectiveDecay(v, d_emb, state_dim=regime.state_scalars)
        raise ValueError(f"Unknown track: {track}")

    raise ValueError(f"Unknown arm: {arm}")


# ---------------------------------------------------------------------------
# Bonus Geometry Diagnostic: Continuous Unit-Quaternion Spin(3) + M_reset + quat_to_so3_6d
# ---------------------------------------------------------------------------
def quat_mul(p: torch.Tensor, q: torch.Tensor) -> torch.Tensor:
    pw, px, py, pz = p.unbind(-1)
    qw, qx, qy, qz = q.unbind(-1)
    return torch.stack(
        [
            pw * qw - px * qx - py * qy - pz * qz,
            pw * qx + px * qw + py * qz - pz * qy,
            pw * qy - px * qz + py * qw + pz * qx,
            pw * qz + px * qy - py * qx + pz * qw,
        ],
        dim=-1,
    )


def quat_normalize(q: torch.Tensor, eps: float = 1e-8) -> torch.Tensor:
    return q / (torch.linalg.vector_norm(q, dim=-1, keepdim=True) + eps)


def quat_to_so3_6d(q: torch.Tensor) -> torch.Tensor:
    """Full 2-column Spin(3) -> SO(3) quadratic projection (trivial stabilizer, separates {e, r, r^2})."""
    w, x, y, z = q.unbind(-1)
    c1x = 1.0 - 2.0 * (y * y + z * z)
    c1y = 2.0 * (x * y + w * z)
    c1z = 2.0 * (x * z - w * y)
    c2x = 2.0 * (x * y - w * z)
    c2y = 1.0 - 2.0 * (x * x + z * z)
    c2z = 2.0 * (y * z + w * x)
    return torch.stack([c1x, c1y, c1z, c2x, c2y, c2z], dim=-1)


def m_reset_parallel_scan(u: torch.Tensor, m: torch.Tensor, q0: torch.Tensor) -> torch.Tensor:
    """Strictly associative O(log T) scan for pointed reset monoid M_reset = Spin(3) x {0, 1}.

    Monoid operation (u2, m2) o (u1, m1):
      - If m2 == 1: (u2 (x) u1, m2 * m1)
      - If m2 == 0: (u2, 0)  [resets to unit quaternion u2]
    Preserves ||q_t|| == 1 everywhere with zero decay and zero zero-norm singularity.

    Args:
      u: [B, T, M, 4] unit quaternions
      m: [B, T, M, 1] binary compose/reset flags in {0, 1} (STE during train, exact {0, 1} at eval)
      q0: [B, M, 4] unit initial quaternions
    Returns:
      q: [B, T, M, 4] unit quaternions
    """
    seq_len = u.shape[1]
    pu = u
    pm = m
    stride = 1
    while stride < seq_len:
        u_cur = pu[:, stride:]
        m_cur = pm[:, stride:]
        u_prev = pu[:, :-stride]
        m_prev = pm[:, :-stride]
        composed = quat_normalize(quat_mul(u_cur, u_prev))
        u_new = quat_normalize((1.0 - m_cur) * u_cur + m_cur * composed)
        m_new = m_cur * m_prev
        pu = torch.cat([pu[:, :stride], u_new], dim=1)
        pm = torch.cat([pm[:, :stride], m_new], dim=1)
        stride *= 2
    composed0 = quat_normalize(quat_mul(pu, q0.unsqueeze(1)))
    return quat_normalize((1.0 - pm) * pu + pm * composed0)


class A5SpinorResetModel(nn.Module):
    """F_su2_spinor + M_reset + full 2-column quat_to_so3_6d readout for A_5 (60 classes)."""

    arm_name = "F_su2_spinor_M_reset"

    def __init__(self, vocab_size: int = 3, n_out: int = 60, n_quats: int = 8, d_emb: int = 16, d_mlp: int = 96):
        super().__init__()
        self.n_quats = n_quats
        self.state_scalars = n_quats * 4  # 32 scalars (unit quaternions)
        self.emb = nn.Embedding(vocab_size, d_emb)
        self.w_q = nn.Linear(d_emb, n_quats * 4)
        self.w_m = nn.Linear(d_emb, n_quats)
        nn.init.normal_(self.w_q.weight, mean=0.0, std=0.4)
        with torch.no_grad():
            bias = torch.zeros(n_quats, 4)
            bias[:, 0] = 1.0
            self.w_q.bias.copy_(bias.view(-1))
        nn.init.constant_(self.w_m.bias, 1.5)  # bias toward compose (m=1) initially
        q0_init = torch.zeros(n_quats, 4)
        q0_init[:, 0] = 1.0
        self.q0_raw = nn.Parameter(q0_init)
        # Full 2-column SO(3) 6D readout (sign-invariant under q -> -q, trivial stabilizer!)
        self.head = nn.Sequential(
            nn.Linear(n_quats * 6, d_mlp),
            nn.GELU(),
            nn.Linear(d_mlp, n_out),
        )

    def _step_params(self, e: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
        B, T, _ = e.shape
        u = quat_normalize(self.w_q(e).view(B, T, self.n_quats, 4))
        m_prob = torch.sigmoid(self.w_m(e)).view(B, T, self.n_quats, 1)
        m_hard = (m_prob >= 0.5).to(m_prob.dtype)
        m = (m_hard - m_prob.detach() + m_prob) if self.training else m_hard
        q0 = quat_normalize(self.q0_raw).unsqueeze(0).expand(B, -1, -1)
        return u, m, q0

    def extract_features(self, e: torch.Tensor) -> torch.Tensor:
        u, m, q0 = self._step_params(e)
        q = m_reset_parallel_scan(u, m, q0)
        return quat_to_so3_6d(q).flatten(-2)

    def extract_features_sequential(self, e: torch.Tensor) -> torch.Tensor:
        u, m, q = self._step_params(e)
        outs = []
        for t in range(e.shape[1]):
            comp = quat_normalize(quat_mul(u[:, t], q))
            q = quat_normalize((1.0 - m[:, t]) * u[:, t] + m[:, t] * comp)
            outs.append(quat_to_so3_6d(q).flatten(-2))
        return torch.stack(outs, dim=1)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.head(self.extract_features(self.emb(x)))


class A5GRUModel(nn.Module):
    arm_name = "A5_gru"

    def __init__(self, vocab_size: int = 3, n_out: int = 60, hidden_size: int = 36, d_emb: int = 16, d_mlp: int = 56):
        super().__init__()
        self.state_scalars = hidden_size
        self.emb = nn.Embedding(vocab_size, d_emb)
        self.gru = nn.GRU(input_size=d_emb, hidden_size=hidden_size, batch_first=True)
        self.head = nn.Sequential(
            nn.Linear(hidden_size, d_mlp),
            nn.GELU(),
            nn.Linear(d_mlp, n_out),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        out, _ = self.gru(self.emb(x))
        return self.head(out)


class A5SoftGDNModel(nn.Module):
    arm_name = "A5_soft_gdn"

    def __init__(self, vocab_size: int = 3, n_out: int = 60, n_heads: int = 2, d_head: int = 8, d_emb: int = 16, d_mlp: int = 132):
        super().__init__()
        self.gdn = FactorizedGDN(vocab_size=vocab_size, d_emb=d_emb, n_heads=n_heads, d_head=d_head, hard_bypass=False)
        # Drop unused binary readout from base class so count_params reflects only active A5 parameters
        self.gdn.readout = nn.Identity()
        self.state_scalars = self.gdn.state_scalars
        self.head = nn.Sequential(
            nn.LayerNorm(n_heads * d_head),
            nn.Linear(n_heads * d_head, d_mlp),
            nn.GELU(),
            nn.Linear(d_mlp, n_out),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        e = self.gdn.emb(x)
        feats = self.gdn.extract_all_features(e)
        return self.head(feats)
