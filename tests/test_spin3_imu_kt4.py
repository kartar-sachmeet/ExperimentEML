"""Comprehensive unit tests for Kill-Test KT-4 (Spin(3) 6-DoF IMU Attitude Estimation).

Covers:
  1. Geodesic attitude metric: q vs -q double-cover invariance = 0.0 deg, exact 90.0 / 180.0 deg,
     strict zero-norm rejection (ValueError), and Kahan atan2 smooth loss gradient stability at 0 deg.
  2. Classical AttitudeInEKF convergence on synthetic 3-axis gyro bias & 0-g dropout safety.
  3. Spin(3) x {0, 1} pointed reset monoid parallel O(log T) vs sequential O(T) exact parity
     across power-of-2 and non-power-of-2 lengths with active resets.
  4. Exact SO(3) OOD equivariance invariance for Spin3ParallelScanModel, Spin3GravityFusionModel,
     InEKF, Madgwick, and DirectGyro under arbitrary (q_yaw, q_B) rotations.
  5. Zero train/test trial leakage, 6-DoF sensor isolation (no magnetometer), and matched ~10.2K
     parameter budgets across all 5 learned arms.
  6. Projection quantization hooks (R2 Log8, FP8-E4M3, INT8) clean restoration & JSON/MD ledger integrity.
"""
from __future__ import annotations

import json
import math
import unittest
from pathlib import Path

import numpy as np
import torch

from experiments.spin3_imu_kt4.data import (
    GRAVITY_MPS2,
    IMUBatch,
    TEST_DISTURBED_TRIALS,
    TEST_NOMINAL_TRIALS,
    TRAIN_TRIALS,
    apply_ood_so3_transform,
    assert_zero_leakage,
    extract_eval_windows,
    generate_simulated_physics_trial,
    np_quat_exp_half,
    np_quat_mul,
    np_quat_normalize,
    np_quat_rotate_vec_inv,
)
from experiments.spin3_imu_kt4.filters import (
    InEKFParams,
    geodesic_angle_deg,
    geodesic_loss_rad,
    quat_normalize,
    run_attitude_inekf,
    run_direct_gyro,
    run_madgwick,
)
from experiments.spin3_imu_kt4.models import (
    FrameAlignedGRUModel,
    InEKFResidualMLP,
    Spin3GravityFusionModel,
    Spin3ParallelScanModel,
    StandardGRUModel,
    count_params,
    m_reset_parallel_scan_right,
    m_reset_sequential_scan_right,
    quantized_projections,
)
from experiments.spin3_imu_kt4.run_kt4 import OUT_JSON, OUT_MD, evaluate_locked_verdict


class TestSpin3IMUKT4(unittest.TestCase):
    def test_geodesic_metric_invariance_angles_and_zero_norm_rejection(self) -> None:
        q = quat_normalize(torch.tensor([[0.5, -0.5, 0.5, -0.5], [1.0, 0.0, 0.0, 0.0]], dtype=torch.float64))
        # Antipodal double-cover invariance: q vs -q == 0.0 deg
        err_antipodal = geodesic_angle_deg(q, -q)
        self.assertLess(float(err_antipodal.abs().max().item()), 1e-12)

        # Exact 90.0 deg rotation around X: q_90 = [cos(45 deg), sin(45 deg), 0, 0]
        s2 = 1.0 / math.sqrt(2.0)
        q_id = torch.tensor([[1.0, 0.0, 0.0, 0.0]], dtype=torch.float64)
        q_90 = torch.tensor([[s2, s2, 0.0, 0.0]], dtype=torch.float64)
        q_180 = torch.tensor([[0.0, 0.0, 1.0, 0.0]], dtype=torch.float64)
        self.assertAlmostEqual(float(geodesic_angle_deg(q_90, q_id).item()), 90.0, places=6)
        self.assertAlmostEqual(float(geodesic_angle_deg(-q_90, q_id).item()), 90.0, places=6)
        self.assertAlmostEqual(float(geodesic_angle_deg(q_180, q_id).item()), 180.0, places=6)

        # Strict rejection of zero-norm quaternion predictions
        q_zero = torch.tensor([[0.0, 0.0, 0.0, 0.0]], dtype=torch.float32)
        with self.assertRaises(ValueError):
            _ = geodesic_angle_deg(q_zero, q_id.float())

        # Smooth Kahan atan2 loss agrees with acos metric and has finite non-NaN gradient at 0.0 deg
        q_var = q.clone().float().requires_grad_(True)
        loss_zero = geodesic_loss_rad(q_var, -q.float()).sum()
        loss_zero.backward()
        self.assertIsNotNone(q_var.grad)
        self.assertTrue(bool(torch.isfinite(q_var.grad).all().item()))

        torch.manual_seed(11)
        qa = quat_normalize(torch.randn(32, 4))
        qb = quat_normalize(torch.randn(32, 4))
        deg_from_loss = geodesic_loss_rad(qa, qb) * (180.0 / math.pi)
        deg_exact = geodesic_angle_deg(qa, qb)
        self.assertLess(float((deg_from_loss - deg_exact).abs().max().item()), 1e-3)

    def test_inekf_gyro_bias_convergence_and_zero_g_dropout_safety(self) -> None:
        # Construct clean 3D rotation trajectory with constant unseen gyro bias b_true
        dt = 0.005
        T = 1600  # 8.0 seconds of 3D excitation
        t = np.arange(T + 1, dtype=np.float64) * dt
        omega_true = np.stack(
            [
                1.4 * np.sin(2.0 * math.pi * 0.7 * t),
                1.2 * np.cos(2.0 * math.pi * 0.5 * t),
                1.0 * np.sin(2.0 * math.pi * 0.9 * t + 0.4),
            ],
            axis=-1,
        )
        q_traj = np.zeros((T + 1, 4), dtype=np.float64)
        q_traj[0] = np.array([1.0, 0.0, 0.0, 0.0])
        for i in range(1, T + 1):
            q_traj[i] = np_quat_normalize(np_quat_mul(q_traj[i - 1], np_quat_exp_half(omega_true[i] * dt)))

        g_enu = np.broadcast_to(np.array([[0.0, 0.0, GRAVITY_MPS2]]), (T + 1, 3))
        acc_clean = np_quat_rotate_vec_inv(q_traj, g_enu)

        b_true = np.array([0.05, -0.04, 0.035], dtype=np.float64)  # ~4.1 deg/s total bias!
        gyr_biased = omega_true[1:] + b_true[None, :]
        acc_meas = acc_clean[1:].copy()
        # Inject a 50-step complete 0-g accelerometer dropout mid-flight
        acc_meas[600:650] = 0.0

        batch = IMUBatch(
            gyr=torch.from_numpy(gyr_biased[None, :, :]).float(),
            acc=torch.from_numpy(acc_meas[None, :, :]).float(),
            q0=torch.from_numpy(q_traj[0:1]).float(),
            q_true=torch.from_numpy(q_traj[1:][None, :, :]).float(),
            dt=dt,
        )

        q_dg = run_direct_gyro(batch)
        q_mad = run_madgwick(batch, beta=0.05)
        params = InEKFParams(sigma_g=0.01, sigma_bg=0.01, sigma_a=0.3, k_acc=2.0, p0_bg=0.05 ** 2)
        q_ekf, bg_ekf = run_attitude_inekf(batch, params, use_double=True)

        self.assertTrue(bool(torch.isfinite(q_mad).all().item()))
        self.assertTrue(bool(torch.isfinite(q_ekf).all().item()))

        dg_final_err = float(geodesic_angle_deg(q_dg[:, -1], batch.q_true[:, -1]).item())
        ekf_final_err = float(geodesic_angle_deg(q_ekf[:, -1], batch.q_true[:, -1]).item())
        bg_err = float(np.linalg.norm(bg_ekf[0, -1].numpy() - b_true))

        # DirectGyro drifts heavily (> 15 deg), while InEKF locks onto b_true and holds < 1.5 deg!
        self.assertGreater(dg_final_err, 15.0)
        self.assertLess(ekf_final_err, 1.5)
        self.assertLess(bg_err, 0.01)

    def test_spin3_parallel_vs_sequential_scan_exact_parity(self) -> None:
        torch.manual_seed(2026)
        for seq_len in (1, 7, 63, 256, 1024):
            u = quat_normalize(torch.randn(4, seq_len, 8, 4))
            m = (torch.rand(4, seq_len, 8, 1) > 0.2).float()
            q0 = quat_normalize(torch.randn(4, 8, 4))

            q_par = m_reset_parallel_scan_right(u, m, q0)
            q_seq = m_reset_sequential_scan_right(u, m, q0)

            norms = torch.linalg.vector_norm(q_par, dim=-1)
            self.assertLess(float((norms - 1.0).abs().max().item()), 1e-5)
            max_deg = float(geodesic_angle_deg(q_par, q_seq).max().item())
            self.assertLess(max_deg, 1e-2, f"Scan parity failed at T={seq_len}: {max_deg} deg")

        # Full model parallel vs sequential parity with non-zero weights and active resets
        trial = generate_simulated_physics_trial("par_test", "train", seed=77, n_steps=600)
        batch = extract_eval_windows([trial], seq_len=129, stride=129)
        model = Spin3ParallelScanModel().eval()
        with torch.no_grad():
            model.w_u.weight.normal_(0.0, 0.08)
            model.w_m.weight.normal_(0.0, 1.5)
            model.w_m.bias.fill_(0.0)
            model.w_readout.weight.normal_(0.0, 0.08)
            qp = model(batch)
            qs = model.forward_sequential(batch)
            self.assertLess(float(geodesic_angle_deg(qp, qs).max().item()), 1e-2)

    def test_so3_ood_equivariance_invariance(self) -> None:
        trial = generate_simulated_physics_trial("equiv_test", "test_nominal", seed=123, n_steps=1000)
        nom_batch = extract_eval_windows([trial], seq_len=128, stride=128)
        ood_batch, _ = apply_ood_so3_transform(nom_batch, seed=999)

        torch.manual_seed(55)
        sp = Spin3ParallelScanModel().eval()
        sg = Spin3GravityFusionModel().eval()
        gru = StandardGRUModel().eval()
        with torch.no_grad():
            sp.w_u.weight.normal_(0.0, 0.06)
            sp.w_readout.weight.normal_(0.0, 0.06)
            sg.step_fc2.weight.normal_(0.0, 0.1)
            gru.fc2.weight.normal_(0.0, 0.2)

            # Exact 3D SO(3)-equivariant models & classical filters must be invariant (< 1e-3 deg) under OOD SO(3)
            for name, fn in [
                ("DirectGyro", lambda b: run_direct_gyro(b)),
                ("InEKF", lambda b: run_attitude_inekf(b, InEKFParams(), use_double=True)[0]),
                ("Spin3_ParallelScan", lambda b: sp(b)),
                ("Spin3_GravityFusion", lambda b: sg(b)),
            ]:
                e_nom = float(geodesic_angle_deg(fn(nom_batch), nom_batch.q_true).mean().item())
                e_ood = float(geodesic_angle_deg(fn(ood_batch), ood_batch.q_true).mean().item())
                self.assertLess(
                    abs(e_nom - e_ood),
                    1e-3,
                    f"{name} broke SO(3) equivariance: nom={e_nom}, ood={e_ood}",
                )

            # Madgwick (2010 Eq. 26) uses [0, -4x, -4y, 0] Jacobian row (exact world-yaw equivariant, <0.05 deg body shift)
            m_nom = float(geodesic_angle_deg(run_madgwick(nom_batch, beta=0.04), nom_batch.q_true).mean().item())
            m_ood = float(geodesic_angle_deg(run_madgwick(ood_batch, beta=0.04), ood_batch.q_true).mean().item())
            self.assertLess(abs(m_nom - m_ood), 0.05)

            # Non-equivariant coordinate GRU error changes under unseen OOD SO(3)
            g_nom = float(geodesic_angle_deg(gru(nom_batch), nom_batch.q_true).mean().item())
            g_ood = float(geodesic_angle_deg(gru(ood_batch), ood_batch.q_true).mean().item())
            self.assertGreater(abs(g_nom - g_ood), 0.1)

    def test_zero_flight_leakage_and_matched_parameter_budgets(self) -> None:
        assert_zero_leakage(TRAIN_TRIALS, TEST_NOMINAL_TRIALS, TEST_DISTURBED_TRIALS)
        self.assertEqual(len(set(TRAIN_TRIALS) & set(TEST_NOMINAL_TRIALS)), 0)
        self.assertEqual(len(set(TRAIN_TRIALS) & set(TEST_DISTURBED_TRIALS)), 0)
        self.assertEqual(len(set(TEST_NOMINAL_TRIALS) & set(TEST_DISTURBED_TRIALS)), 0)

        with self.assertRaises(AssertionError):
            assert_zero_leakage(("flight_X",), ("flight_X",), ("flight_Y",))

        ekf_p = InEKFParams()
        arms = [
            InEKFResidualMLP(ekf_p),
            StandardGRUModel(),
            FrameAlignedGRUModel(),
            Spin3ParallelScanModel(),
            Spin3GravityFusionModel(),
        ]
        counts = {m.arm_name: count_params(m) for m in arms}
        for name, n_p in counts.items():
            self.assertTrue(9_800 <= n_p <= 10_600, f"{name} param budget {n_p} outside matched 10K band")
        # Verify our primary Spin3_ParallelScan uses no more parameters than GRU, FrameAligned_GRU, or InEKF_Residual_MLP
        self.assertLessEqual(counts["Spin3_ParallelScan"], counts["GRU"])
        self.assertLessEqual(counts["Spin3_ParallelScan"], counts["FrameAligned_GRU"])
        self.assertLessEqual(counts["Spin3_ParallelScan"], counts["InEKF_Residual_MLP"])

    def test_quantization_hook_restoration_and_saved_artifacts(self) -> None:
        trial = generate_simulated_physics_trial("q_test", "train", seed=31, n_steps=500)
        batch = extract_eval_windows([trial], seq_len=64, stride=64)
        sp = Spin3ParallelScanModel().eval()
        with torch.no_grad():
            sp.w_u.weight.normal_(0.0, 0.08)
            q_before = sp(batch).clone()
            for fmt in ("r2_log8", "fp8_e4m3", "int8"):
                with quantized_projections(sp, fmt):
                    q_quant = sp(batch)
                    self.assertTrue(bool(torch.isfinite(q_quant).all().item()))
            q_after = sp(batch)
            self.assertEqual(float((q_before - q_after).abs().max().item()), 0.0)

        self.assertTrue(Path(OUT_JSON).exists(), f"Missing {OUT_JSON}")
        self.assertTrue(Path(OUT_MD).exists(), f"Missing {OUT_MD}")

        data = json.loads(Path(OUT_JSON).read_text())
        self.assertEqual(data["experiment"], "SPIN3_IMU_KT4")
        self.assertEqual(data["seeds"], [101, 202, 303])
        self.assertIn(
            data["verdict"]["locked_verdict"],
            {"PASS_SPIN3_IMU_WEDGE", "CONDITIONAL_PARITY_ONLY", "STOP_CLASSICAL_INEKF_WINS"},
        )
        # Re-verify locked verdict deterministically from saved aggregated metrics
        recomputed = evaluate_locked_verdict(data["aggregated_metrics"], data["quantization_audit"])
        self.assertEqual(recomputed["locked_verdict"], data["verdict"]["locked_verdict"])

        # Verify all 21 trials have valid 64-char hex SHA-256 digests and zero train/test overlap in manifest
        tr_splits: dict[str, set[str]] = {"train": set(), "test_nominal": set(), "test_disturbed": set()}
        for tr in data["provenance"]["trials"]:
            self.assertEqual(len(tr["sha256"]), 64)
            tr_splits[tr["split"]].add(tr["name"])
        assert_zero_leakage(list(tr_splits["train"]), list(tr_splits["test_nominal"]), list(tr_splits["test_disturbed"]))

        md_text = Path(OUT_MD).read_text()
        self.assertIn(data["verdict"]["locked_verdict"], md_text)
        self.assertIn("Spin3_ParallelScan", md_text)
        self.assertIn("InEKF_Residual_MLP", md_text)


if __name__ == "__main__":
    unittest.main()
