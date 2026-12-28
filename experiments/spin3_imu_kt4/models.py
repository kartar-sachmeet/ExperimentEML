"""Neural baselines, Spin(3) parallel-scan architecture, and Log8/FP8/INT8 quantization hooks for KT-4.

Matched-Parameter Learned Arms (~10.1K - 10.8K trainable parameters each):
  1. InEKFResidualMLP     (~10.2K params): Tier-2 Hybrid (`AI-IMU`/`AirIMU`/`TLIO`-style) causal
                          multi-scale 1D-TCN + MLP predicting (delta_gyr, delta_acc, log_r_scale)
                          into the train-tuned 6-state AttitudeInEKF.
  2. StandardGRU          (~10.2K params, 46 scalars = 92 B BF16): Standard coordinate nn.GRU
                          initialized from quat_to_so3_6d(q0), predicting normalized quaternion.
  3. FrameAlignedGRU      (~10.2K params, 49 scalars = 98 B BF16): Body-frame incremental GRUCell
                          receiving [gyr, acc/g, R(q_{t-1})^T e_z, ||gyr||, ||acc||/g - 1] and
                          integrating q_t = q_{t-1} (x) exp(0.5 * d_theta_t).
  4. Spin3ParallelScan    (~10.6K params, 32 scalars = 64 B BF16): OUR PRIMARY MODEL —
                          F_su2_spinor + M_reset (Spin(3) x {0, 1}) O(log T) parallel associative
                          scan + full 2-column quat_to_so3_6d readout, with SO(3)-equivariant
                          body-vector/invariant encoder.
  5. Spin3GravityFusion   (~10.4K params, 7 scalars = 14 B BF16): CLEARLY LABELED SEQUENTIAL O(T)
                          ARCHITECTURAL VARIANT — closed-loop SO(3)-equivariant Spin(3) + online
                          gyro-bias observer closing the body-frame gravity innovation loop.
"""
from __future__ import annotations

from contextlib import contextmanager
from typing import Iterator

import torch
import torch.nn as nn
import torch.nn.functional as F

from experiments.log8_7b_heldout import compare_baselines, qat_log8
from experiments.spin3_imu_kt4.data import GRAVITY_MPS2, IMUBatch
from experiments.spin3_imu_kt4.filters import (
    InEKFParams,
    gravity_dir_body,
    quat_exp_half,
    quat_mul,
    quat_normalize,
    quat_to_so3_6d,
    run_attitude_inekf,
    so3_6d_to_matrix,
)


def count_params(model: nn.Module) -> int:
    return sum(p.numel() for p in model.parameters() if p.requires_grad)


def equivariant_clamp_vec(v: torch.Tensor, max_norm: float, eps: float = 1e-8) -> torch.Tensor:
    """Radially bound 3D vector norm via max_norm * tanh(||v|| / max_norm) (100% SO(3)-equivariant)."""
    n = torch.linalg.vector_norm(v, dim=-1, keepdim=True)
    scale = (max_norm * torch.tanh(n / max_norm)) / n.clamp_min(eps)
    return torch.where(n > eps, v * scale, v)


# ---------------------------------------------------------------------------
# Pointed Reset Monoid M_reset = Spin(3) x {0, 1} Right-Multiplication Scans
# ---------------------------------------------------------------------------
def m_reset_parallel_scan_right(u: torch.Tensor, m: torch.Tensor, q0: torch.Tensor) -> torch.Tensor:
    """Strictly associative O(log T) Hillis-Steele/Blelloch scan for right-multiplied M_reset.

    Body-frame IMU transition at step t:
      - If m_t == 1 (compose): q_t = q_{t-1} (x) u_t
      - If m_t == 0 (reset):   q_t = u_t

    Associative monoid operator (u_prev, m_prev) (+) (u_cur, m_cur):
      u_comb = normalize((1 - m_cur) * u_cur + m_cur * (u_prev (x) u_cur))
      m_comb = m_prev * m_cur
    Preserves ||q_t|| == 1 everywhere with zero decay and zero zero-norm singularity.

    Args:
      u:  [B, T, M, 4] unit quaternions
      m:  [B, T, M, 1] binary compose/reset flags in {0, 1} (STE during train, exact {0, 1} at eval)
      q0: [B, M, 4] unit initial quaternions
    Returns:
      q:  [B, T, M, 4] unit quaternions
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
        composed = quat_normalize(quat_mul(u_prev, u_cur))
        u_new = quat_normalize((1.0 - m_cur) * u_cur + m_cur * composed)
        m_new = m_cur * m_prev
        pu = torch.cat([pu[:, :stride], u_new], dim=1)
        pm = torch.cat([pm[:, :stride], m_new], dim=1)
        stride *= 2
    composed0 = quat_normalize(quat_mul(q0.unsqueeze(1), pu))
    return quat_normalize((1.0 - pm) * pu + pm * composed0)


def m_reset_sequential_scan_right(u: torch.Tensor, m: torch.Tensor, q0: torch.Tensor) -> torch.Tensor:
    """Reference O(T) sequential right-multiplied M_reset scan (for parity & timing verification)."""
    q = q0
    outs = []
    for t in range(u.shape[1]):
        ut = u[:, t]
        mt = m[:, t]
        comp = quat_normalize(quat_mul(q, ut))
        q = quat_normalize((1.0 - mt) * ut + mt * comp)
        outs.append(q)
    return torch.stack(outs, dim=1)


# ---------------------------------------------------------------------------
# Causal Parallel SO(3)-Equivariant Body-Vector & Invariant Feature Extractor
# ---------------------------------------------------------------------------
def causal_window_mean_vec(x: torch.Tensor, window: int) -> torch.Tensor:
    """Exact causal sliding-window mean over time dim=1 via prefix cumsum (O(log T), SO(3)-equivariant).

    x: [B, T, ..., 3] -> returns [B, T, ..., 3] where step t averages x[:, max(0, t-window+1):t+1].
    Compute cumsum in float64 to eliminate catastrophic cancellation on long T=4096 streams.
    """
    if window <= 1:
        return x
    T = x.shape[1]
    xd = x.double()
    csum = torch.cumsum(xd, dim=1)
    if T > window:
        shifted = torch.cat([ torch.zeros_like(csum[:, :window]), csum[:, :-window] ], dim=1)
    else:
        shifted = torch.zeros_like(csum)
    counts = torch.arange(1, T + 1, device=x.device, dtype=torch.float64).clamp_max(window)
    view_shape = [1, T] + [1] * (x.ndim - 2)
    return ((csum - shifted) / counts.view(*view_shape)).to(x.dtype)


def build_so3_equivariant_bank(
    gyr: torch.Tensor,
    acc: torch.Tensor,
    dt: float,
) -> tuple[torch.Tensor, torch.Tensor]:
    """Build 10 causal SO(3)-equivariant body 3-vectors and 56 SO(3)-invariant scalar features.

    Under any body/sensor frame rotation v' = R_B^T v (det(R_B) = +1):
      - Every vector channel u_c transforms identically as u'_c = R_B^T u_c.
      - Every scalar feature s_j is strictly invariant (s'_j == s_j to machine precision).
    All operations across time T use parallel elementwise ops and prefix cumsums (O(log T)).
    """
    v_gyr = gyr  # [B, T, 3] rad/s
    v_acc = acc / GRAVITY_MPS2  # [B, T, 3] dimensionless specific force
    v_dacc = torch.cat([torch.zeros_like(v_acc[:, :1]), (v_acc[:, 1:] - v_acc[:, :-1]) / max(dt, 1e-4)], dim=1)
    # Clamp extreme finite-difference spikes radially (SO(3)-equivariant)
    v_dacc = equivariant_clamp_vec(v_dacc, max_norm=30.0)

    # Kinematic Coriolis identity: when linear accel == 0, d(a/g)/dt + omega_true x (a/g) == 0
    # => v_kin = d(a/g)/dt + gyr x (a/g) ~= b_g x (a/g)
    v_coriolis = torch.linalg.cross(v_gyr, v_acc, dim=-1)
    v_kin = equivariant_clamp_vec(v_dacc + v_coriolis, max_norm=20.0)
    # Instantaneous perpendicular gyro bias proxy: (a/g) x (b_g x (a/g)) ~= ||a/g||^2 b_{g,perp}
    a_norm_sq = (v_acc * v_acc).sum(dim=-1, keepdim=True).clamp_min(0.25)
    v_bperp = equivariant_clamp_vec(torch.linalg.cross(v_acc, v_kin, dim=-1) / a_norm_sq, max_norm=0.5)

    # Multi-timescale causal vector channels (1, 16, 64, 256 steps = 3.5 ms, 56 ms, 224 ms, 896 ms)
    vec_bank = torch.stack(
        [
            v_gyr,
            causal_window_mean_vec(v_gyr, 16),
            causal_window_mean_vec(v_gyr, 64),
            v_acc,
            causal_window_mean_vec(v_acc, 16),
            causal_window_mean_vec(v_acc, 64),
            v_coriolis,
            causal_window_mean_vec(v_kin, 16),
            causal_window_mean_vec(v_bperp, 64),
            causal_window_mean_vec(v_bperp, 256),
        ],
        dim=2,
    )  # [B, T, 10, 3]

    # Upper-triangular Gram invariants <u_i, u_j> (10*11/2 = 55) + (||v_acc|| - 1) (1) = 56 invariants
    gram = torch.matmul(vec_bank, vec_bank.transpose(-1, -2))  # [B, T, 10, 10]
    tri_i, tri_j = torch.triu_indices(10, 10, device=gyr.device)
    gram_flat = gram[:, :, tri_i, tri_j]  # [B, T, 55]
    # Signed log1p compression keeps high-g shocks bounded without breaking SO(3) invariance
    gram_comp = torch.sign(gram_flat) * torch.log1p(gram_flat.abs())
    acc_dev = torch.linalg.vector_norm(v_acc, dim=-1, keepdim=True) - 1.0  # [B, T, 1]
    invariants = torch.cat([gram_comp, acc_dev], dim=-1)  # [B, T, 56]
    return vec_bank, invariants


# ---------------------------------------------------------------------------
# Arm 4: InEKF + Residual MLP (Tier-2 Hybrid Classical + Learned Competitor)
# ---------------------------------------------------------------------------
class CausalConv1d(nn.Module):
    def __init__(self, in_ch: int, out_ch: int, kernel_size: int, dilation: int = 1):
        super().__init__()
        self.left_pad = (kernel_size - 1) * dilation
        self.conv = nn.Conv1d(in_ch, out_ch, kernel_size=kernel_size, dilation=dilation)

    def forward(self, x_bct: torch.Tensor) -> torch.Tensor:
        return self.conv(F.pad(x_bct, (self.left_pad, 0)))


class InEKFResidualMLP(nn.Module):
    """Tuned 6-state AttitudeInEKF + causal 1D-TCN/MLP predicting residuals & adaptive noise."""

    arm_name = "InEKF_Residual_MLP"
    is_parallel_scan = False
    # Persistent filter scalars: 4 (q) + 3 (b_g) + 21 (6x6 sym P) = 28 filter scalars (+ causal conv delay)
    state_scalars = 43

    def __init__(self, ekf_params: InEKFParams, d_conv: int = 36, d_mlp: int = 48):
        super().__init__()
        self.ekf_params = ekf_params
        self.c1 = CausalConv1d(8, d_conv, kernel_size=5, dilation=1)
        self.c2 = CausalConv1d(d_conv, d_conv, kernel_size=5, dilation=4)
        self.fc1 = nn.Linear(d_conv, d_mlp)
        self.fc2 = nn.Linear(d_mlp, 9)  # [delta_gyr (3), delta_acc (3), log_r_scale (3)]
        # Initialize residual head to zero so step-0 starts at exact tuned InEKF!
        nn.init.zeros_(self.fc2.weight)
        nn.init.zeros_(self.fc2.bias)

    @property
    def state_bytes_bf16(self) -> int:
        return 2 * self.state_scalars

    def predict_residuals(self, gyr: torch.Tensor, acc: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
        v_acc = acc / GRAVITY_MPS2
        g_norm = torch.linalg.vector_norm(gyr, dim=-1, keepdim=True)
        a_dev = torch.linalg.vector_norm(v_acc, dim=-1, keepdim=True) - 1.0
        feats = torch.cat([gyr, v_acc, g_norm, a_dev], dim=-1)  # [B, T, 8]
        x = feats.transpose(1, 2)  # [B, 8, T]
        x = F.gelu(self.c1(x))
        x = F.gelu(self.c2(x))
        h = F.gelu(self.fc1(x.transpose(1, 2)))
        raw = self.fc2(h)
        delta_gyr = 0.20 * torch.tanh(raw[..., 0:3])
        delta_acc = 8.0 * torch.tanh(raw[..., 3:6])
        log_r_scale = 4.0 * torch.tanh(raw[..., 6:9])
        return delta_gyr, delta_acc, log_r_scale

    def forward(self, batch: IMUBatch, use_double_ekf: bool = False) -> torch.Tensor:
        d_gyr, d_acc, log_r = self.predict_residuals(batch.gyr, batch.acc)
        q_traj, _ = run_attitude_inekf(
            batch,
            self.ekf_params,
            delta_gyr=d_gyr,
            delta_acc=d_acc,
            log_r_scale=log_r,
            use_double=use_double_ekf,
        )
        return q_traj


# ---------------------------------------------------------------------------
# Arm 5: Standard Coordinate GRU (Matched ~10.2K Params)
# ---------------------------------------------------------------------------
class StandardGRUModel(nn.Module):
    arm_name = "GRU"
    is_parallel_scan = False

    def __init__(self, hidden_size: int = 46, d_mlp: int = 48):
        super().__init__()
        self.hidden_size = hidden_size
        self.state_scalars = hidden_size
        self.init_h = nn.Linear(6, hidden_size)
        self.gru = nn.GRU(input_size=6, hidden_size=hidden_size, batch_first=True)
        self.fc1 = nn.Linear(hidden_size, d_mlp)
        self.fc2 = nn.Linear(d_mlp, 4)
        with torch.no_grad():
            self.fc2.bias.copy_(torch.tensor([1.0, 0.0, 0.0, 0.0]))

    @property
    def state_bytes_bf16(self) -> int:
        return 2 * self.state_scalars

    def forward(self, batch: IMUBatch) -> torch.Tensor:
        x = torch.cat([batch.gyr, batch.acc / GRAVITY_MPS2], dim=-1)  # [B, T, 6]
        h0 = torch.tanh(self.init_h(quat_to_so3_6d(batch.q0))).unsqueeze(0)  # [1, B, H]
        out, _ = self.gru(x, h0)
        q_raw = self.fc2(F.gelu(self.fc1(out)))
        return quat_normalize(q_raw, eps=1e-8)


# ---------------------------------------------------------------------------
# Arm 6: Frame-Aligned GRU (Body-Frame Incremental Delta-Quat + Gravity Feedback)
# ---------------------------------------------------------------------------
class FrameAlignedGRUModel(nn.Module):
    arm_name = "FrameAligned_GRU"
    is_parallel_scan = False

    def __init__(self, hidden_size: int = 45, d_mlp: int = 48):
        super().__init__()
        self.hidden_size = hidden_size
        self.state_scalars = hidden_size + 4  # hidden vector + body->world quaternion
        self.cell = nn.GRUCell(input_size=11, hidden_size=hidden_size)
        self.fc1 = nn.Linear(hidden_size, d_mlp)
        self.fc2 = nn.Linear(d_mlp, 6)  # [rate_corr (3), tilt_step (3)]
        # Start at exact DirectGyro on step 0
        nn.init.zeros_(self.fc2.weight)
        nn.init.zeros_(self.fc2.bias)

    @property
    def state_bytes_bf16(self) -> int:
        return 2 * self.state_scalars

    def forward(self, batch: IMUBatch) -> torch.Tensor:
        gyr = batch.gyr
        v_acc = batch.acc / GRAVITY_MPS2
        B, T, _ = gyr.shape
        dt = float(batch.dt)

        g_norm = torch.linalg.vector_norm(gyr, dim=-1, keepdim=True)
        a_dev = torch.linalg.vector_norm(v_acc, dim=-1, keepdim=True) - 1.0

        q = quat_normalize(batch.q0)
        h = gyr.new_zeros((B, self.hidden_size))
        outs = []

        for t in range(T):
            g_hat = gravity_dir_body(q)  # [B, 3] body-frame predicted ENU +Z
            inp = torch.cat([gyr[:, t], v_acc[:, t], g_hat, g_norm[:, t], a_dev[:, t]], dim=-1)  # [B, 11]
            h = self.cell(inp, h)
            corr = self.fc2(F.gelu(self.fc1(h)))
            d_omega = 0.25 * torch.tanh(corr[:, 0:3])
            d_tilt = 0.02 * torch.tanh(corr[:, 3:6])
            d_theta = (gyr[:, t] + d_omega) * dt + d_tilt
            q = quat_normalize(quat_mul(q, quat_exp_half(d_theta)))
            outs.append(q)

        return torch.stack(outs, dim=1)


# ---------------------------------------------------------------------------
# Arm 7 (Primary Ours): F_su2_spinor + M_reset + quat_to_so3_6d (O(log T) Scan!)
# ---------------------------------------------------------------------------
class Spin3ParallelScanModel(nn.Module):
    """Pure O(log T) associative Spin(3) x {0, 1} scan + quat_to_so3_6d readout (100% SO(3)-equivariant)."""

    arm_name = "Spin3_ParallelScan"
    is_parallel_scan = True

    def __init__(self, n_quats: int = 8, d_inv: int = 56, d_hid: int = 49):
        super().__init__()
        self.n_quats = n_quats
        self.n_aux = n_quats - 1
        self.state_scalars = n_quats * 4  # 8 * 4 = 32 unit-quaternion scalars (64 B BF16)

        self.norm_inv = nn.LayerNorm(d_inv)
        self.fc1 = nn.Linear(d_inv, d_hid)
        self.fc2 = nn.Linear(d_hid, d_hid)
        # Project invariant hidden state to mixing weights over the 10 SO(3)-equivariant body vectors
        self.w_u = nn.Linear(d_hid, n_quats * 10)
        # Binary M_reset gates for the 7 auxiliary multi-horizon spinor channels (channel 0 keeps m=1)
        self.w_m = nn.Linear(d_hid, self.n_aux)
        # Post-scan SO(3)-equivariant readout combining invariant hidden state + quat_to_so3_6d observables
        self.w_readout = nn.Linear(d_hid + 2 * self.n_aux, self.n_aux)

        # Initialize near clean DirectGyro so step-0 starts physically stable
        nn.init.zeros_(self.w_u.weight)
        nn.init.zeros_(self.w_u.bias)
        nn.init.constant_(self.w_m.bias, 1.5)  # start biased toward compose (m=1), learns selective resets
        nn.init.zeros_(self.w_readout.weight)
        nn.init.zeros_(self.w_readout.bias)

    @property
    def state_bytes_bf16(self) -> int:
        return 2 * self.state_scalars

    def _encode_scan_inputs(
        self, batch: IMUBatch
    ) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor, torch.Tensor, torch.Tensor]:
        B, T, _ = batch.gyr.shape
        dt = float(batch.dt)
        vec_bank, inv = build_so3_equivariant_bank(batch.gyr, batch.acc, dt)  # [B,T,10,3], [B,T,56]

        h = F.gelu(self.fc1(self.norm_inv(inv)))
        h = F.gelu(self.fc2(h))  # [B, T, d_hid]

        alpha = self.w_u(h).view(B, T, self.n_quats, 10)
        # Equivariant linear combination of 3D body vectors: [B, T, M, 10] @ [B, T, 10, 3] -> [B, T, M, 3]
        delta_vec = torch.matmul(alpha, vec_bank)
        delta_omega = equivariant_clamp_vec(delta_vec, max_norm=0.35)
        omega_eff = batch.gyr.unsqueeze(2) + delta_omega  # [B, T, M, 3]
        u = quat_exp_half(omega_eff * dt)  # [B, T, M, 4] exact unit spinors

        # Binary M_reset gates: channel 0 is continuous attitude carrier (m=1); channels 1..M-1 use STE {0,1}
        m_aux_prob = torch.sigmoid(self.w_m(h)).unsqueeze(-1)  # [B, T, M-1, 1]
        m_aux_hard = (m_aux_prob >= 0.5).to(m_aux_prob.dtype)
        m_aux = (m_aux_hard - m_aux_prob.detach() + m_aux_prob) if self.training else m_aux_hard
        m_one = torch.ones((B, T, 1, 1), dtype=u.dtype, device=u.device)
        m = torch.cat([m_one, m_aux], dim=2)  # [B, T, M, 1]

        # Initial spinors: channel 0 starts at q0; auxiliary reset channels start at identity (1,0,0,0)
        q_id = u.new_zeros((B, self.n_aux, 4))
        q_id[..., 0] = 1.0
        q_init = torch.cat([quat_normalize(batch.q0).unsqueeze(1), q_id], dim=1)  # [B, M, 4]
        return u, m, q_init, h, vec_bank

    def _readout_from_scan(
        self,
        q_scan: torch.Tensor,
        h: torch.Tensor,
        vec_bank: torch.Tensor,
    ) -> torch.Tensor:
        q_main = q_scan[:, :, 0, :]     # [B, T, 4]
        q_aux = q_scan[:, :, 1:, :]     # [B, T, M-1, 4]

        # Full 2-column Spin(3) -> SO(3) 6D projection (sign-invariant under q -> -q, trivial stabilizer)
        sixd_aux = quat_to_so3_6d(q_aux)       # [B, T, M-1, 6]
        R_aux = so3_6d_to_matrix(sixd_aux)     # [B, T, M-1, 3, 3]

        # SO(3)-invariant trace scalar cos(theta_k) = 0.5 * (tr(R_k) - 1)
        tr_aux = 0.5 * (R_aux[..., 0, 0] + R_aux[..., 1, 1] + R_aux[..., 2, 2] - 1.0)  # [B, T, M-1]

        # Transport smoothed body bias-proxy vector (channel 8: v_bperp_w64) by R_aux (100% SO(3)-equivariant!)
        v_bias_proxy = vec_bank[:, :, 8, :]    # [B, T, 3]
        v_acc_smooth = vec_bank[:, :, 4, :]    # [B, T, 3]
        rot_vecs = torch.matmul(R_aux, v_bias_proxy.unsqueeze(2).unsqueeze(-1)).squeeze(-1)  # [B, T, M-1, 3]
        align_inv = (rot_vecs * v_acc_smooth.unsqueeze(2)).sum(dim=-1)   # [B, T, M-1] invariant inner product

        read_in = torch.cat([h, tr_aux, align_inv], dim=-1)  # [B, T, d_hid + 2*(M-1)]
        beta = self.w_readout(read_in).unsqueeze(-1)         # [B, T, M-1, 1]
        d_theta = equivariant_clamp_vec((beta * rot_vecs).sum(dim=2), max_norm=0.12)  # [B, T, 3]
        return quat_normalize(quat_mul(q_main, quat_exp_half(d_theta)))

    def forward(self, batch: IMUBatch) -> torch.Tensor:
        u, m, q_init, h, vec_bank = self._encode_scan_inputs(batch)
        q_scan = m_reset_parallel_scan_right(u, m, q_init)
        return self._readout_from_scan(q_scan, h, vec_bank)

    def forward_sequential(self, batch: IMUBatch) -> torch.Tensor:
        """Exact sequential O(T) scan execution path for parity and latency comparison."""
        u, m, q_init, h, vec_bank = self._encode_scan_inputs(batch)
        q_scan = m_reset_sequential_scan_right(u, m, q_init)
        return self._readout_from_scan(q_scan, h, vec_bank)


# ---------------------------------------------------------------------------
# Arm 8 (Labeled Sequential Variant): Spin(3) + Closed-Loop Gravity/Bias Fusion
# ---------------------------------------------------------------------------
class Spin3GravityFusionModel(nn.Module):
    """Clearly labeled O(T) sequential Spin(3) + online body-frame gravity/bias observer variant.

    Trades away O(log T) parallel scan to close the body-frame gravity feedback loop
    e_grav = (a / max(||a||, 1)) x (R(q_{t-1})^T e_z) in 7 scalars (14 B BF16) while preserving
    exact 3D SO(3) sensor/world-yaw equivariance.
    """

    arm_name = "Spin3_GravityFusion"
    is_parallel_scan = False
    state_scalars = 7  # 4 (unit spinor q) + 3 (online body gyro-bias vector b_hat)

    def __init__(self, d_inv: int = 56, d_hid: int = 56, d_step: int = 53):
        super().__init__()
        self.norm_inv = nn.LayerNorm(d_inv)
        self.fc1 = nn.Linear(d_inv, d_hid)
        self.fc2 = nn.Linear(d_hid, d_hid)
        self.step_fc1 = nn.Linear(d_hid + 5, d_step)
        self.step_fc2 = nn.Linear(d_step, 5)  # [kp_logit, ki_logit, eta_b_logit, c_kin, c_bperp]

        nn.init.zeros_(self.step_fc2.weight)
        with torch.no_grad():
            # Start as gentle Mahony-like SO(3) observer (kp ~ 0.6, ki ~ 0.05)
            self.step_fc2.bias.copy_(torch.tensor([-0.5, -3.0, -2.0, 0.0, 0.0]))

    @property
    def state_bytes_bf16(self) -> int:
        return 2 * self.state_scalars

    def forward(self, batch: IMUBatch) -> torch.Tensor:
        gyr = batch.gyr
        acc = batch.acc
        B, T, _ = gyr.shape
        dt = float(batch.dt)

        vec_bank, inv = build_so3_equivariant_bank(gyr, acc, dt)
        h = F.gelu(self.fc2(F.gelu(self.fc1(self.norm_inv(inv)))))  # [B, T, d_hid]

        q = quat_normalize(batch.q0)
        b_hat = gyr.new_zeros((B, 3))
        outs = []

        for t in range(T):
            at = acc[:, t]
            wt = gyr[:, t]
            a_norm = torch.linalg.vector_norm(at, dim=-1, keepdim=True)
            valid_a = (a_norm > 1.0).to(gyr.dtype)
            a_unit = torch.where(a_norm > 1.0, at / a_norm.clamp_min(1.0), torch.zeros_like(at))

            g_hat = gravity_dir_body(q)  # [B, 3] transforms as R_B^T g_hat
            e_grav = valid_a * torch.linalg.cross(a_unit, g_hat, dim=-1)  # exact restoring axis!

            # 5 exact SO(3)-invariant closed-loop scalars
            s_ag = (a_unit * g_hat).sum(dim=-1, keepdim=True)
            s_en = torch.linalg.vector_norm(e_grav, dim=-1, keepdim=True)
            s_bn = torch.linalg.vector_norm(b_hat, dim=-1, keepdim=True)
            s_bg = (b_hat * g_hat).sum(dim=-1, keepdim=True)
            s_we = ((wt - b_hat) * e_grav).sum(dim=-1, keepdim=True)

            step_in = torch.cat([h[:, t], s_ag, s_en, s_bn, s_bg, s_we], dim=-1)
            gates = self.step_fc2(F.gelu(self.step_fc1(step_in)))

            kp = F.softplus(gates[:, 0:1]) * valid_a
            ki = 0.25 * F.softplus(gates[:, 1:2]) * valid_a
            eta_b = 0.2 * torch.sigmoid(gates[:, 2:3])
            c_kin = 0.05 * torch.tanh(gates[:, 3:4])
            c_bp = 0.15 * torch.tanh(gates[:, 4:5])

            v_kin_t = vec_bank[:, t, 7, :]    # v_kin_w16
            v_bperp_t = vec_bank[:, t, 8, :]  # v_bperp_w64

            b_upd = b_hat + dt * (-ki * e_grav + c_bp * v_bperp_t) - (dt * eta_b) * b_hat
            b_hat = equivariant_clamp_vec(b_upd, max_norm=0.25)

            omega_eff = wt - b_hat + c_kin * v_kin_t
            d_theta = omega_eff * dt + (kp * dt) * e_grav
            q = quat_normalize(quat_mul(q, quat_exp_half(d_theta)))
            outs.append(q)

        return torch.stack(outs, dim=1)


# ---------------------------------------------------------------------------
# Bit-Exact Projection Quantization Context Manager (R2 Log8 vs FP8-E4M3 vs INT8)
# ---------------------------------------------------------------------------
@contextmanager
def quantized_projections(model: nn.Module, fmt: str) -> Iterator[None]:
    """Quantize all Linear & Conv1d projections (weights + activations) while keeping spinor state FP32.

    Supported formats:
      - 'fp32':     unquantized baseline
      - 'r2_log8':  repository exact 1/8-octave Log8 (qat_log8.log8_dequant)
      - 'fp8_e4m3': IEEE/OCP FP8-E4M3fn max 448 + subnormals (compare_baselines.fp8_e4m3_dequant)
      - 'int8':     symmetric per-vector INT8 [-127, 127] (compare_baselines.int8_sym_dequant)
    """
    if fmt == "fp32":
        yield
        return

    qfn = {
        "r2_log8": qat_log8.log8_dequant,
        "fp8_e4m3": compare_baselines.fp8_e4m3_dequant,
        "int8": compare_baselines.int8_sym_dequant,
    }[fmt]

    patched: list[tuple[nn.Module, object]] = []
    for mod in model.modules():
        if isinstance(mod, nn.Linear):
            qw = qfn(mod.weight.data).to(mod.weight.dtype)

            def make_linear_fwd(m: nn.Linear, w_q: torch.Tensor):
                def fwd(x: torch.Tensor) -> torch.Tensor:
                    qx = qfn(x).to(x.dtype)
                    b = None if m.bias is None else m.bias.to(x.dtype)
                    return F.linear(qx, w_q.to(x.dtype), b)

                return fwd

            patched.append((mod, mod.forward))
            mod.forward = make_linear_fwd(mod, qw)  # type: ignore[method-assign]

        elif isinstance(mod, nn.Conv1d):
            # Quantize each output filter row [C_out, C_in * K] and per-timestep input channel vector
            w_shape = mod.weight.data.shape
            qw_flat = qfn(mod.weight.data.reshape(w_shape[0], -1)).reshape(w_shape).to(mod.weight.dtype)

            def make_conv_fwd(m: nn.Conv1d, w_q: torch.Tensor):
                def fwd(x: torch.Tensor) -> torch.Tensor:
                    # x is [B, C_in, L]; quantize per timestep across channels [B, L, C_in]
                    qx = qfn(x.transpose(1, 2)).transpose(1, 2).to(x.dtype)
                    b = None if m.bias is None else m.bias.to(x.dtype)
                    return F.conv1d(
                        qx,
                        w_q.to(x.dtype),
                        b,
                        stride=m.stride,
                        padding=m.padding,
                        dilation=m.dilation,
                        groups=m.groups,
                    )

                return fwd

            patched.append((mod, mod.forward))
            mod.forward = make_conv_fwd(mod, qw_flat)  # type: ignore[method-assign]

    try:
        yield
    finally:
        for mod, orig_fwd in patched:
            mod.forward = orig_fwd  # type: ignore[method-assign]
