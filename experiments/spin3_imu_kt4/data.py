"""Dataset loading, SHA-256 provenance, OOD SO(3) transforms, and stress regimes for KT-4.

Primary Real Dataset:
  Berlin Robust Orientation Estimation Assessment Dataset (BROAD)
  D. Laidig, M. Caruso, A. Cereatti, T. Seel, "BROAD—A Benchmark for Robust Inertial
  Orientation Estimation," Data 6(7):72, 2021. DOI: 10.3390/data6070072 (CC-BY-4.0).
  Hardware: myon aktos-t 6-DoF/9-DoF IMU @ 285.7143 Hz (dt = 0.0035 s) + 8-camera Optitrack OMC.

Verified Frame & Quaternion Convention (empirically checked on fast 3D motion):
  - Quaternions are unit [w, x, y, z] mapping Body -> ENU World:
      v_ENU = q (x) (0, v_body) (x) q*
  - Stationary accelerometer specific force in ENU is +g e_z = [0, 0, +9.81] m/s^2:
      a_rest_body = q* (x) (0, 0, 0, +9.81) (x) q = R(q)^T [0, 0, +9.81]^T
  - Body-frame gyroscope kinematics (imu_gyr in rad/s):
      q_t = q_{t-1} (x) exp(0.5 * (gyr_t - b_g) * dt)
    where index alignment matches BROAD's updateBatch: sensor sample t transitions q[t-1] -> q[t].
  - Strictly 6-DoF IMU inputs only: every arm receives ONLY (gyr_3, acc_3) and initial pose q_0.
    Magnetometer channels (imu_mag) are never read or exposed to any arm.
"""
from __future__ import annotations

import dataclasses
import hashlib
import math
import urllib.request
from pathlib import Path
from typing import Any

import numpy as np
import scipy.io as spio
import torch

BROAD_REPO_RAW_BASE = "https://raw.githubusercontent.com/dlaidig/broad/main/data_mat"
BROAD_DOI = "10.3390/data6070072"
BROAD_LICENSE = "CC-BY-4.0"
DEFAULT_CACHE_DIR = Path("/dev/shm/imu_data")
GRAVITY_MPS2 = 9.81
BROAD_FS_HZ = 285.7142857142857
BROAD_DT_SEC = 1.0 / BROAD_FS_HZ  # Exact 0.0035 s (3.5 ms)

# Strictly disjoint trial splits (zero overlap between train, nominal test, and disturbed test)
TRAIN_TRIALS: tuple[str, ...] = (
    "01_undisturbed_slow_rotation_A",
    "04_undisturbed_slow_rotation_with_breaks_A",
    "06_undisturbed_fast_rotation_A",
    "08_undisturbed_fast_rotation_with_breaks_A",
    "10_undisturbed_slow_translation_A",
    "15_undisturbed_fast_translation_A",
    "17_undisturbed_fast_translation_with_breaks_A",
    "19_undisturbed_slow_combined_240s",
    "21_undisturbed_fast_combined",
)

TEST_NOMINAL_TRIALS: tuple[str, ...] = (
    "02_undisturbed_slow_rotation_B",
    "05_undisturbed_slow_rotation_with_breaks_B",
    "07_undisturbed_fast_rotation_B",
    "09_undisturbed_fast_rotation_with_breaks_B",
    "11_undisturbed_slow_translation_B",
    "16_undisturbed_fast_translation_B",
    "22_undisturbed_fast_combined_240s",
)

TEST_DISTURBED_TRIALS: tuple[str, ...] = (
    "24_disturbed_tapping_A",
    "25_disturbed_tapping_B",
    "26_disturbed_phone_vibration_A",
    "27_disturbed_phone_vibration_B",
    "39_disturbed_mixed",
)


@dataclasses.dataclass
class TrialRecord:
    name: str
    split: str
    source: str  # "REAL_BROAD_OMC" or "SIMULATED_PHYSICS"
    url: str | None
    sha256: str
    bytes_size: int
    fs_hz: float
    dt_sec: float
    gyr: np.ndarray       # [N, 3] float64 rad/s
    acc: np.ndarray       # [N, 3] float64 m/s^2
    quat: np.ndarray      # [N, 4] float64 [w, x, y, z] unit body->ENU (may have NaNs outside valid)
    movement: np.ndarray  # [N] bool
    valid: np.ndarray     # [N] bool (True where gyr, acc, quat are all finite and ||quat|| > 0.5)


@dataclasses.dataclass
class IMUBatch:
    gyr: torch.Tensor     # [B, T, 3] float32 rad/s
    acc: torch.Tensor     # [B, T, 3] float32 m/s^2
    q0: torch.Tensor      # [B, 4] float32 unit quaternion [w, x, y, z]
    q_true: torch.Tensor  # [B, T, 4] float32 unit quaternion [w, x, y, z]
    dt: float
    trial_names: list[str] | None = None


def assert_zero_leakage(
    train_names: tuple[str, ...] | list[str] = TRAIN_TRIALS,
    test_nominal_names: tuple[str, ...] | list[str] = TEST_NOMINAL_TRIALS,
    test_disturbed_names: tuple[str, ...] | list[str] = TEST_DISTURBED_TRIALS,
) -> None:
    """Strictly verify zero trial overlap across train and all held-out test splits."""
    s_tr = set(train_names)
    s_tn = set(test_nominal_names)
    s_td = set(test_disturbed_names)
    if s_tr & s_tn:
        raise AssertionError(f"Train / Test-Nominal flight leakage detected: {s_tr & s_tn}")
    if s_tr & s_td:
        raise AssertionError(f"Train / Test-Disturbed flight leakage detected: {s_tr & s_td}")
    if s_tn & s_td:
        raise AssertionError(f"Test-Nominal / Test-Disturbed overlap detected: {s_tn & s_td}")


# ---------------------------------------------------------------------------
# NumPy Quaternion & SO(3) Helpers (for deterministic dataset transforms)
# ---------------------------------------------------------------------------
def np_quat_mul(p: np.ndarray, q: np.ndarray) -> np.ndarray:
    pw, px, py, pz = p[..., 0], p[..., 1], p[..., 2], p[..., 3]
    qw, qx, qy, qz = q[..., 0], q[..., 1], q[..., 2], q[..., 3]
    return np.stack(
        [
            pw * qw - px * qx - py * qy - pz * qz,
            pw * qx + px * qw + py * qz - pz * qy,
            pw * qy - px * qz + py * qw + pz * qx,
            pw * qz + px * qy - py * qx + pz * qw,
        ],
        axis=-1,
    )


def np_quat_conj(q: np.ndarray) -> np.ndarray:
    out = q.copy()
    out[..., 1:] *= -1.0
    return out


def np_quat_normalize(q: np.ndarray, eps: float = 1e-12) -> np.ndarray:
    n = np.linalg.norm(q, axis=-1, keepdims=True)
    return q / np.maximum(n, eps)


def np_quat_exp_half(omega_dt: np.ndarray) -> np.ndarray:
    ang = np.linalg.norm(omega_dt, axis=-1, keepdims=True)
    half = 0.5 * ang
    scale = np.where(ang > 1e-8, np.sin(half) / np.maximum(ang, 1e-8), 0.5 - (ang * ang) / 48.0)
    return np.concatenate([np.cos(half), omega_dt * scale], axis=-1)


def np_quat_rotate_vec(q: np.ndarray, v: np.ndarray) -> np.ndarray:
    """Compute q (x) (0, v) (x) q*."""
    vq = np.concatenate([np.zeros(v.shape[:-1] + (1,), dtype=v.dtype), v], axis=-1)
    return np_quat_mul(np_quat_mul(q, vq), np_quat_conj(q))[..., 1:]


def np_quat_rotate_vec_inv(q: np.ndarray, v: np.ndarray) -> np.ndarray:
    """Compute q* (x) (0, v) (x) q = R(q)^T v."""
    return np_quat_rotate_vec(np_quat_conj(q), v)


# ---------------------------------------------------------------------------
# Real BROAD Loader + Fallback Rigid-Body Simulator
# ---------------------------------------------------------------------------
def _load_single_broad_trial(name: str, split: str, cache_dir: Path) -> TrialRecord:
    cache_dir.mkdir(parents=True, exist_ok=True)
    mat_path = cache_dir / f"{name}.mat"
    url = f"{BROAD_REPO_RAW_BASE}/{name}.mat"
    if not mat_path.exists():
        raw = urllib.request.urlopen(url, timeout=30).read()
        mat_path.write_bytes(raw)
    else:
        raw = mat_path.read_bytes()

    sha = hashlib.sha256(raw).hexdigest()
    m = spio.loadmat(mat_path)
    gyr = np.asarray(m["imu_gyr"], dtype=np.float64)
    acc = np.asarray(m["imu_acc"], dtype=np.float64)
    quat = np.asarray(m["opt_quat"], dtype=np.float64)
    mov = np.asarray(m["movement"]).squeeze().astype(bool)
    fs = float(np.asarray(m["sampling_rate"]).item())
    dt = 1.0 / fs

    finite_q = ~np.isnan(quat).any(axis=-1)
    q_norm = np.where(finite_q, np.linalg.norm(np.nan_to_num(quat, nan=0.0), axis=-1), 0.0)
    valid = (
        finite_q
        & (q_norm > 0.5)
        & (~np.isnan(gyr).any(axis=-1))
        & (~np.isnan(acc).any(axis=-1))
    )
    # Normalize valid ground-truth quaternions cleanly
    quat_clean = quat.copy()
    quat_clean[valid] = np_quat_normalize(quat_clean[valid])

    return TrialRecord(
        name=name,
        split=split,
        source="REAL_BROAD_OMC",
        url=url,
        sha256=sha,
        bytes_size=len(raw),
        fs_hz=fs,
        dt_sec=dt,
        gyr=gyr,
        acc=acc,
        quat=quat_clean,
        movement=mov,
        valid=valid,
    )


def generate_simulated_physics_trial(
    name: str,
    split: str,
    seed: int,
    n_steps: int = 12_000,
    fs_hz: float = 200.0,
    disturbed: bool = False,
) -> TrialRecord:
    """Physically realistic 6-DoF rigid-body IMU simulator (strictly labeled SIMULATED_PHYSICS).

    Used ONLY for deterministic synthetic unit tests or if network + /dev/shm cache are unreachable.
    Models smooth 3D multi-frequency angular kinematics, stationary break intervals, time-varying
    random-walk gyro bias, 0.5% scale/cross-axis misalignment, world linear accelerations
    differentiated twice to corrupt body specific force, and optional vibration/tapping bursts.
    """
    rng = np.random.default_rng(seed)
    dt = 1.0 / fs_hz
    t = np.arange(n_steps, dtype=np.float64) * dt

    # Smooth 3-axis angular rates with periodic stationary breaks
    freqs = rng.uniform(0.15, 1.3, size=(3, 3))
    phases = rng.uniform(0.0, 2.0 * math.pi, size=(3, 3))
    amps = rng.uniform(0.3, 2.4 if not disturbed else 3.2, size=(3, 3))
    omega_true = np.zeros((n_steps, 3), dtype=np.float64)
    for ax in range(3):
        for k in range(3):
            omega_true[:, ax] += amps[ax, k] * np.sin(2.0 * math.pi * freqs[ax, k] * t + phases[ax, k])

    # Insert stationary breaks (20% of timeline)
    mov = np.ones(n_steps, dtype=bool)
    for start in range(400, n_steps - 600, 2200):
        omega_true[start : start + 400] = 0.0
        mov[start : start + 400] = False

    # Integrate exact ground-truth quaternion trajectory q_t = q_{t-1} (x) exp(0.5 * omega_true[t] * dt)
    q_init = np_quat_normalize(rng.normal(size=(4,)))
    quat = np.zeros((n_steps, 4), dtype=np.float64)
    quat[0] = q_init
    dqs = np_quat_exp_half(omega_true * dt)
    for i in range(1, n_steps):
        quat[i] = np_quat_normalize(np_quat_mul(quat[i - 1], dqs[i]))

    # World linear acceleration a_lin_world(t) (zero during stationary breaks)
    lin_freqs = rng.uniform(0.3, 1.8, size=(3, 2))
    lin_ph = rng.uniform(0.0, 2.0 * math.pi, size=(3, 2))
    lin_amp = rng.uniform(0.4, 3.5 if disturbed else 1.8, size=(3, 2))
    a_world = np.zeros((n_steps, 3), dtype=np.float64)
    for ax in range(3):
        for k in range(2):
            a_world[:, ax] += lin_amp[ax, k] * np.sin(2.0 * math.pi * lin_freqs[ax, k] * t + lin_ph[ax, k])
    a_world[~mov] = 0.0
    a_world[:, 2] += GRAVITY_MPS2  # Specific force in ENU = a_lin_ENU + [0, 0, +g]

    acc_true_body = np_quat_rotate_vec_inv(quat, a_world)

    # Sensor imperfections: turn-on bias + random walk + scale/misalignment + white noise
    b0 = rng.uniform(-0.015, 0.015, size=(1, 3))
    b_rw = np.cumsum(rng.normal(0.0, 0.0008 * math.sqrt(dt), size=(n_steps, 3)), axis=0)
    misalign = np.eye(3) + rng.normal(0.0, 0.003, size=(3, 3))
    gyr_noise = rng.normal(0.0, 0.006, size=(n_steps, 3))
    acc_noise = rng.normal(0.0, 0.06, size=(n_steps, 3))

    gyr = (omega_true @ misalign.T) + b0 + b_rw + gyr_noise
    acc = (acc_true_body @ misalign.T) + acc_noise

    if disturbed:
        burst = rng.random(n_steps) < 0.08
        gyr[burst] += rng.standard_cauchy(size=(int(burst.sum()), 3)).clip(-0.3, 0.3) * 0.08
        acc[burst] += rng.standard_cauchy(size=(int(burst.sum()), 3)).clip(-15.0, 15.0) * 1.2

    digest = hashlib.sha256(quat[:64].tobytes() + gyr[:64].tobytes()).hexdigest()
    return TrialRecord(
        name=name,
        split=split,
        source="SIMULATED_PHYSICS",
        url=None,
        sha256=digest,
        bytes_size=int(gyr.nbytes + acc.nbytes + quat.nbytes),
        fs_hz=fs_hz,
        dt_sec=dt,
        gyr=gyr,
        acc=acc,
        quat=quat,
        movement=mov,
        valid=np.ones(n_steps, dtype=bool),
    )


def load_kt4_dataset(
    cache_dir: Path = DEFAULT_CACHE_DIR,
    allow_simulated_fallback: bool = True,
) -> dict[str, Any]:
    """Load real BROAD 6-DoF IMU + Optitrack dataset (with strict zero-leakage check)."""
    assert_zero_leakage()
    try:
        train_records = [_load_single_broad_trial(n, "train", cache_dir) for n in TRAIN_TRIALS]
        nom_records = [_load_single_broad_trial(n, "test_nominal", cache_dir) for n in TEST_NOMINAL_TRIALS]
        dist_records = [_load_single_broad_trial(n, "test_disturbed", cache_dir) for n in TEST_DISTURBED_TRIALS]
        dataset_source = "REAL_BROAD_OMC"
    except Exception as exc:
        if not allow_simulated_fallback:
            raise
        train_records = [
            generate_simulated_physics_trial(f"sim_train_{i:02d}", "train", 1000 + i, disturbed=False)
            for i in range(6)
        ]
        nom_records = [
            generate_simulated_physics_trial(f"sim_nom_{i:02d}", "test_nominal", 2000 + i, disturbed=False)
            for i in range(4)
        ]
        dist_records = [
            generate_simulated_physics_trial(f"sim_dist_{i:02d}", "test_disturbed", 3000 + i, disturbed=True)
            for i in range(4)
        ]
        dataset_source = f"SIMULATED_PHYSICS (fallback due to: {exc})"

    assert_zero_leakage(
        [r.name for r in train_records],
        [r.name for r in nom_records],
        [r.name for r in dist_records],
    )
    return {
        "dataset_source": dataset_source,
        "train": train_records,
        "test_nominal": nom_records,
        "test_disturbed": dist_records,
        "dt_sec": float(train_records[0].dt_sec),
        "fs_hz": float(train_records[0].fs_hz),
    }


# ---------------------------------------------------------------------------
# Contiguous Window Extraction & Batch Sampling
# ---------------------------------------------------------------------------
def _valid_window_starts(rec: TrialRecord, seq_len: int, stride: int, min_movement_frac: float = 0.5) -> list[int]:
    need = seq_len + 1
    n = len(rec.quat)
    if n < need:
        return []
    # Fast prefix-sum check for 100% valid contiguous span of length seq_len + 1
    inv_csum = np.concatenate([[0], np.cumsum((~rec.valid).astype(np.int64))])
    mov_csum = np.concatenate([[0], np.cumsum(rec.movement.astype(np.int64))])
    starts: list[int] = []
    min_mov = int(math.ceil(min_movement_frac * need))
    for s in range(0, n - need + 1, stride):
        if (inv_csum[s + need] - inv_csum[s]) == 0 and (mov_csum[s + need] - mov_csum[s]) >= min_mov:
            starts.append(s)
    return starts


def extract_eval_windows(
    records: list[TrialRecord],
    seq_len: int = 1024,
    stride: int = 512,
    min_movement_frac: float = 0.5,
) -> IMUBatch:
    """Extract deterministic contiguous evaluation windows of length T=seq_len across trials."""
    gyr_list: list[np.ndarray] = []
    acc_list: list[np.ndarray] = []
    q0_list: list[np.ndarray] = []
    qt_list: list[np.ndarray] = []
    names: list[str] = []

    for rec in records:
        for s in _valid_window_starts(rec, seq_len=seq_len, stride=stride, min_movement_frac=min_movement_frac):
            q0_list.append(rec.quat[s])
            # Sensor sample t in [s+1 .. s+seq_len] transitions q[t-1] -> q[t]
            gyr_list.append(rec.gyr[s + 1 : s + seq_len + 1])
            acc_list.append(rec.acc[s + 1 : s + seq_len + 1])
            qt_list.append(rec.quat[s + 1 : s + seq_len + 1])
            names.append(rec.name)

    if not q0_list:
        raise RuntimeError(f"No valid contiguous windows of length {seq_len} found!")

    return IMUBatch(
        gyr=torch.from_numpy(np.stack(gyr_list, axis=0)).float(),
        acc=torch.from_numpy(np.stack(acc_list, axis=0)).float(),
        q0=torch.from_numpy(np.stack(q0_list, axis=0)).float(),
        q_true=torch.from_numpy(np.stack(qt_list, axis=0)).float(),
        dt=float(records[0].dt_sec),
        trial_names=names,
    )


class TrainWindowPool:
    """Fast contiguous valid-window sampler on TRAIN_TRIALS (zero SO(3) rotation augmentation)."""

    def __init__(self, records: list[TrialRecord], seq_len: int = 256):
        self.records = records
        self.seq_len = seq_len
        self.dt = float(records[0].dt_sec)
        self.index: list[tuple[int, int]] = []
        for ri, rec in enumerate(records):
            # Dense stride-32 valid anchors (including stationary-break transitions, min_mov=0.25)
            for s in _valid_window_starts(rec, seq_len=seq_len, stride=32, min_movement_frac=0.25):
                self.index.append((ri, s))
        if not self.index:
            raise RuntimeError(f"No valid training windows of length {seq_len}")

    def sample_batch(
        self,
        batch_size: int,
        rng: np.random.Generator,
        bias_jitter_std: float = 0.008,
    ) -> IMUBatch:
        """Sample identical paired training batch (no SO(3) augmentation so OOD SO(3) stays strictly unseen)."""
        picks = rng.integers(0, len(self.index), size=batch_size)
        T = self.seq_len
        gyr = np.empty((batch_size, T, 3), dtype=np.float32)
        acc = np.empty((batch_size, T, 3), dtype=np.float32)
        q0 = np.empty((batch_size, 4), dtype=np.float32)
        qt = np.empty((batch_size, T, 4), dtype=np.float32)

        for bi, idx in enumerate(picks):
            ri, s_base = self.index[int(idx)]
            rec = self.records[ri]
            # Small random jitter within [0..31] if valid
            jitter = int(rng.integers(0, 32))
            s = s_base + jitter
            if s + T + 1 > len(rec.quat) or not rec.valid[s : s + T + 1].all():
                s = s_base
            q0[bi] = rec.quat[s]
            gyr[bi] = rec.gyr[s + 1 : s + T + 1]
            acc[bi] = rec.acc[s + 1 : s + T + 1]
            qt[bi] = rec.quat[s + 1 : s + T + 1]

        if bias_jitter_std > 0.0:
            # Mild in-domain turn-on bias jitter shared identically across every learned arm
            b_jit = rng.normal(0.0, bias_jitter_std, size=(batch_size, 1, 3)).astype(np.float32)
            gyr = gyr + b_jit

        return IMUBatch(
            gyr=torch.from_numpy(gyr),
            acc=torch.from_numpy(acc),
            q0=torch.from_numpy(q0),
            q_true=torch.from_numpy(qt),
            dt=self.dt,
        )


# ---------------------------------------------------------------------------
# Held-Out Stress Transforms: (B) Unseen OOD SO(3) & (C) Bias / Vibration / Dropout Shift
# ---------------------------------------------------------------------------
def apply_ood_so3_transform(batch: IMUBatch, seed: int = 20261226) -> tuple[IMUBatch, dict[str, torch.Tensor]]:
    """Apply unseen physically consistent OOD SO(3) world-yaw + 3D body/sensor rotations.

    For each sequence i in 0..B-1:
      - Sample uniform ENU world-yaw q_yaw(psi_i) around +Z (preserving g_ENU = [0, 0, +9.81]).
      - Sample Haar-uniform 3D body/sensor mounting spinor q_B_i in Spin(3) (S^3).
      - Transform:
          q'_0      = q_yaw (x) q_0 (x) q_B
          q'_true_t = q_yaw (x) q_true_t (x) q_B
          gyr'_t    = q_B* (x) (0, gyr_t) (x) q_B = R(q_B)^T gyr_t
          acc'_t    = q_B* (x) (0, acc_t) (x) q_B = R(q_B)^T acc_t
    Spans ALL 3 degrees of freedom of SO(3) uniformly while keeping both rigid-body gyro
    kinematics and ENU gravity direction 100% physically exact.
    """
    rng = np.random.default_rng(seed)
    B = batch.q0.shape[0]

    psi = rng.uniform(-math.pi, math.pi, size=(B,))
    q_yaw = np.stack([np.cos(0.5 * psi), np.zeros(B), np.zeros(B), np.sin(0.5 * psi)], axis=-1)
    q_B = np_quat_normalize(rng.normal(size=(B, 4)))

    q0_np = batch.q0.detach().cpu().numpy().astype(np.float64)
    qt_np = batch.q_true.detach().cpu().numpy().astype(np.float64)
    gyr_np = batch.gyr.detach().cpu().numpy().astype(np.float64)
    acc_np = batch.acc.detach().cpu().numpy().astype(np.float64)

    q0_rot = np_quat_normalize(np_quat_mul(np_quat_mul(q_yaw, q0_np), q_B))
    qt_rot = np_quat_normalize(
        np_quat_mul(np_quat_mul(q_yaw[:, None, :], qt_np), q_B[:, None, :])
    )
    gyr_rot = np_quat_rotate_vec_inv(q_B[:, None, :], gyr_np)
    acc_rot = np_quat_rotate_vec_inv(q_B[:, None, :], acc_np)

    out = IMUBatch(
        gyr=torch.from_numpy(gyr_rot).float(),
        acc=torch.from_numpy(acc_rot).float(),
        q0=torch.from_numpy(q0_rot).float(),
        q_true=torch.from_numpy(qt_rot).float(),
        dt=batch.dt,
        trial_names=batch.trial_names,
    )
    meta = {
        "q_yaw": torch.from_numpy(q_yaw).float(),
        "q_B": torch.from_numpy(q_B).float(),
    }
    return out, meta


def apply_stress_shift(batch: IMUBatch, seed: int = 20261227) -> IMUBatch:
    """Apply severe unseen gyro-bias shift, non-Gaussian motor vibration, and accel dropouts.

    Applied identically to a test batch so every classical and learned arm faces the exact
    same corrupted sensor realization:
      1. Large unseen turn-on gyro bias b0 ~ Uniform([-0.045, +0.045]^3) rad/s (~2.6 deg/s/axis)
         plus continuous random-walk drift (sigma_rw = 0.003 rad/s/sqrt(s)).
      2. Non-Gaussian motor harmonic resonance (75 Hz) + 12% heavy-tailed impulsive shock bursts
         (clipped Cauchy +/-0.25 rad/s gyro, +/-14.0 m/s^2 accel).
      3. Two contiguous 90-150 step (0.32-0.52 s) accelerometer fault windows per sequence:
         - Window 1: 0-g free-fall / accelerometer dropout (acc -> N(0, 0.05^2)).
         - Window 2: sustained high-g lateral pull (+16.0, -11.0, +3.5 m/s^2 corrupted specific force).
    """
    rng = np.random.default_rng(seed)
    gyr_np = batch.gyr.detach().cpu().numpy().astype(np.float64).copy()
    acc_np = batch.acc.detach().cpu().numpy().astype(np.float64).copy()
    B, T, _ = gyr_np.shape
    dt = batch.dt

    # 1. Large unseen turn-on bias + random walk
    b0 = rng.uniform(-0.045, 0.045, size=(B, 1, 3))
    b_rw = np.cumsum(rng.normal(0.0, 0.003 * math.sqrt(dt), size=(B, T, 3)), axis=1)
    gyr_np += b0 + b_rw

    # 2. Structural motor harmonic + heavy-tailed Cauchy vibration bursts
    t_axis = (np.arange(T, dtype=np.float64) * dt)[None, :, None]
    phase = rng.uniform(0.0, 2.0 * math.pi, size=(B, 1, 3))
    gyr_np += 0.035 * np.sin(2.0 * math.pi * 75.0 * t_axis + phase)
    acc_np += 1.40 * np.sin(2.0 * math.pi * 75.0 * t_axis + phase)

    burst_mask = rng.random((B, T)) < 0.12
    n_burst = int(burst_mask.sum())
    if n_burst > 0:
        gyr_np[burst_mask] += np.clip(rng.standard_cauchy((n_burst, 3)) * 0.04, -0.25, 0.25)
        acc_np[burst_mask] += np.clip(rng.standard_cauchy((n_burst, 3)) * 2.5, -14.0, 14.0)

    # 3. Contiguous accelerometer dropout (0-g) and sustained lateral thrust saturation
    if T >= 400:
        for bi in range(B):
            d1_len = int(rng.integers(90, 151))
            d1_start = int(rng.integers(60, T // 2 - d1_len))
            acc_np[bi, d1_start : d1_start + d1_len] = rng.normal(0.0, 0.05, size=(d1_len, 3))

            d2_len = int(rng.integers(90, 151))
            d2_start = int(rng.integers(T // 2 + 20, T - d2_len - 10))
            lateral = rng.normal([16.0, -11.0, 3.5], 0.5, size=(1, 3))
            acc_np[bi, d2_start : d2_start + d2_len] += lateral

    return IMUBatch(
        gyr=torch.from_numpy(gyr_np).float(),
        acc=torch.from_numpy(acc_np).float(),
        q0=batch.q0.clone(),
        q_true=batch.q_true.clone(),
        dt=batch.dt,
        trial_names=batch.trial_names,
    )


def build_provenance_manifest(dataset: dict[str, Any]) -> dict[str, Any]:
    """Build machine-readable dataset provenance manifest with URLs and SHA-256 digests."""
    trials_meta = []
    for split_key in ("train", "test_nominal", "test_disturbed"):
        for r in dataset[split_key]:
            trials_meta.append(
                {
                    "name": r.name,
                    "split": r.split,
                    "source": r.source,
                    "url": r.url,
                    "sha256": r.sha256,
                    "bytes": r.bytes_size,
                    "n_samples": int(len(r.quat)),
                    "n_valid": int(r.valid.sum()),
                    "n_movement_valid": int((r.valid & r.movement).sum()),
                    "fs_hz": round(r.fs_hz, 6),
                    "dt_sec": round(r.dt_sec, 8),
                }
            )
    return {
        "dataset_source": dataset["dataset_source"],
        "citation": "Laidig et al., BROAD—A Benchmark for Robust Inertial Orientation Estimation, Data 6(7):72, 2021",
        "doi": BROAD_DOI,
        "license": BROAD_LICENSE,
        "sampling_rate_hz": round(float(dataset["fs_hz"]), 6),
        "dt_sec": round(float(dataset["dt_sec"]), 8),
        "frame_convention": {
            "quaternion_order": "[w, x, y, z] unit quaternion",
            "mapping": "Body -> ENU World (v_ENU = q * (0, v_body) * conj(q))",
            "gravity_enu_mps2": [0.0, 0.0, GRAVITY_MPS2],
            "gyro_kinematics": "q_t = q_{t-1} (x) exp(0.5 * (gyr_t - b_g) * dt)",
            "inputs_exposed_to_models": "[gyr_x, gyr_y, gyr_z] (rad/s), [acc_x, acc_y, acc_z] (m/s^2), initial pose q_0; magnetometer strictly excluded",
        },
        "split_counts": {
            "n_train_trials": len(dataset["train"]),
            "n_test_nominal_trials": len(dataset["test_nominal"]),
            "n_test_disturbed_trials": len(dataset["test_disturbed"]),
        },
        "trials": trials_meta,
    }
