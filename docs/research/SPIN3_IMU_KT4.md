# Kill-Test `KT-4`: Real 6-DoF IMU Attitude Estimation (`Spin(3)` vs. Classical `InEKF` & `GRU`)

- **Locked Pre-Registered Verdict:** **`STOP_CLASSICAL_INEKF_WINS`**
- **Dataset Provenance:** `REAL_BROAD_OMC` — **BROAD** (Laidig et al., BROAD—A Benchmark for Robust Inertial Orientation Estimation, Data 6(7):72, 2021, DOI `10.3390/data6070072`, `CC-BY-4.0`), `285.71 Hz` (`dt = 0.0035 s`), strictly 6-DoF (`[gyr_3, acc_3]` + `q_0`; magnetometer excluded for all arms).
- **Zero-Leakage Trial Split:** `9` Train flights (`*_A` + `19, 21`) | `7` Held-Out Nominal flights (`*_B` + `22`, `507` `T=1024` windows) | `5` Held-Out Real Hardware Disturbed flights (`tapping`, `phone_vibration`, `mixed`, `373` `T=1024` windows).
- **Seeds & Compute:** `3` paired seeds (`101, 202, 303`), `$0` local CPU (`831.9 s` wall clock).

## 1. Executive Summary & Locked Gate Scorecard

| Pre-Registered Gate Criterion (`Spin3_ParallelScan` Primary) | Measured Value | Threshold | Pass? |
|---|---:|---:|:---:|
| OOD `SO(3)` error ratio `GRU / Spin3_ParallelScan` | `89.29x` | `>= 2.00x` | `PASS` |
| OOD `SO(3)` error ratio `FrameAligned_GRU / Spin3_ParallelScan` | `1.35x` | `>= 2.00x` | `FAIL` |
| Stress-shift improvement vs. tuned `InEKF` | `-5.25%` | `>= +20.0%` | `FAIL` |
| Stress-shift improvement vs. `InEKF + Residual MLP` | `+0.94%` | `>= +20.0%` | `FAIL` |
| `R2 Log8` projection quantization degradation (`stress_shift`) | `-0.005%` | `< +2.00%` | `PASS` |

## 2. Architecture, Parameter & State Budget Parity

| Arm | Category | Scan Complexity | Trainable Params | Persistent State (BF16) | Exact `SO(3)` Equivariant? |
|---|---|:---:|---:|---:|:---:|
| `DirectGyro` | Classical Open-Loop Dead Reckoning | `O(log T) / O(T)` | `0` | `8 B` | `Yes` |
| `Madgwick` | Classical Tuned 6-DoF Gradient Filter | `O(T) sequential` | `1` | `8 B` | `Yes` |
| `InEKF` | Classical Tier-1 6-State Attitude+Bias EKF | `O(T) sequential` | `5` | `86 B` | `Yes` |
| `InEKF_Residual_MLP` | Tier-2 Hybrid InEKF + Causal Residual/Cov MLP | `O(T) sequential` | `10,209` | `86 B` | `No (coord conv)` |
| `GRU` | Standard Neural GRU Baseline | `O(T) sequential` | `10,226` | `92 B` | `No` |
| `FrameAligned_GRU` | Body-Frame Delta-Quat + Gravity GRU | `O(T) sequential` | `10,332` | `98 B` | `World-Yaw Only` |
| `Spin3_ParallelScan` | Ours Primary: Spin(3) x {0,1} Reset Scan + 6D | `O(log T) parallel` | `10,153` | `64 B` | `Yes (Exact)` |
| `Spin3_GravityFusion` | Variant: Closed-Loop Spin(3) Gravity Observer | `O(T) sequential` | `10,052` | `14 B` | `Yes (Exact)` |

## 3. Held-Out Attitude Geodesic Error Across All Regimes (`T = 1024` steps = `3.584 s`, Degrees, Lower is Better)

Metric: `(180 / pi) * 2 * acos(clamp(abs(dot(unit_q, unit_q_true)), 0, 1))` averaged across 3 seeds (`mean ± seed_std`; `[median / p95 / T=1024 final]`).

| Arm | (a) Nominal Held-Out (`507` win) | (b) Unseen OOD `SO(3)` (`507` win) | (c) Real HW Tapping & Vibration (`373` win) | (d) Harsh Bias + Vib + 0-g Dropout (`373` win) | (e) Long Horizon `T=4096` (`14.34 s`) |
|---|---:|---:|---:|---:|---:|
| `DirectGyro` | `0.99° ± 0.00°` (`p95=2.2°`, `fin=1.40°`) | `0.99° ± 0.00°` (`p95=2.2°`, `fin=1.40°`) | `1.08° ± 0.00°` (`p95=2.2°`, `fin=1.80°`) | `3.84° ± 0.10°` (`p95=9.2°`, `fin=7.25°`) | `2.87° ± 0.00°` (`p95=6.5°`, `fin=5.33°`) |
| `Madgwick` | `1.00° ± 0.00°` (`p95=2.3°`, `fin=1.32°`) | `1.00° ± 0.00°` (`p95=2.3°`, `fin=1.34°`) | `1.02° ± 0.00°` (`p95=2.0°`, `fin=1.53°`) | `3.66° ± 0.09°` (`p95=8.6°`, `fin=6.72°`) | `2.17° ± 0.00°` (`p95=4.6°`, `fin=3.58°`) |
| `InEKF` | `1.01° ± 0.00°` (`p95=2.5°`, `fin=1.48°`) | `1.01° ± 0.00°` (`p95=2.5°`, `fin=1.48°`) | `1.07° ± 0.00°` (`p95=2.3°`, `fin=1.73°`) | `3.65° ± 0.09°` (`p95=8.5°`, `fin=6.49°`) | `2.62° ± 0.00°` (`p95=6.4°`, `fin=4.64°`) |
| `InEKF_Residual_MLP` | `1.54° ± 0.12°` (`p95=3.8°`, `fin=2.62°`) | `1.87° ± 0.14°` (`p95=4.9°`, `fin=3.23°`) | `1.52° ± 0.06°` (`p95=3.2°`, `fin=2.73°`) | `3.88° ± 0.15°` (`p95=9.4°`, `fin=7.20°`) | `4.19° ± 0.31°` (`p95=10.1°`, `fin=7.13°`) |
| `GRU` | `50.29° ± 0.95°` (`p95=158.7°`, `fin=51.14°`) | `100.66° ± 0.35°` (`p95=172.9°`, `fin=103.33°`) | `23.58° ± 1.13°` (`p95=74.4°`, `fin=22.73°`) | `31.49° ± 2.50°` (`p95=91.9°`, `fin=23.64°`) | `37.26° ± 0.86°` (`p95=139.5°`, `fin=33.07°`) |
| `FrameAligned_GRU` | `1.53° ± 0.06°` (`p95=3.9°`, `fin=2.70°`) | `1.52° ± 0.10°` (`p95=3.8°`, `fin=2.59°`) | `1.42° ± 0.04°` (`p95=2.9°`, `fin=2.59°`) | `3.98° ± 0.10°` (`p95=9.7°`, `fin=7.57°`) | `5.06° ± 0.16°` (`p95=11.9°`, `fin=9.72°`) |
| `Spin3_ParallelScan` | `1.13° ± 0.04°` (`p95=2.6°`, `fin=2.00°`) | `1.13° ± 0.04°` (`p95=2.6°`, `fin=2.00°`) | `1.25° ± 0.02°` (`p95=2.6°`, `fin=2.31°`) | `3.85° ± 0.10°` (`p95=9.3°`, `fin=7.32°`) | `4.14° ± 0.10°` (`p95=9.6°`, `fin=7.95°`) |
| `Spin3_GravityFusion` | `1.20° ± 0.01°` (`p95=2.9°`, `fin=1.91°`) | `1.20° ± 0.01°` (`p95=2.9°`, `fin=1.91°`) | `1.22° ± 0.01°` (`p95=2.5°`, `fin=2.16°`) | `3.77° ± 0.10°` (`p95=9.0°`, `fin=7.04°`) | `3.61° ± 0.07°` (`p95=8.5°`, `fin=6.58°`) |

## 4. Paired Window-Level 95% Bootstrap Confidence Intervals (`2,000` Resamples)

Negative `Δ deg` (`Candidate − Baseline < 0` and `Ratio < 1.0`) favors the candidate; positive favors the baseline.

| Comparison (`Candidate` vs. `Baseline`) | Regime | Mean `Δ deg` (`95% CI`) | Error Ratio (`95% CI`) |
|---|---|---:|---:|
| `Spin3_ParallelScan` vs. `GRU` | `ood_so3` | `-99.529° [-102.630°, -96.515°]` | `0.011x [0.011x, 0.012x]` |
| `Spin3_ParallelScan` vs. `FrameAligned_GRU` | `ood_so3` | `-0.391° [-0.449°, -0.338°]` | `0.743x [0.716x, 0.769x]` |
| `Spin3_ParallelScan` vs. `InEKF` | `nominal` | `+0.116° [+0.088°, +0.144°]` | `1.115x [1.086x, 1.143x]` |
| `Spin3_ParallelScan` vs. `InEKF` | `stress_shift` | `+0.192° [+0.165°, +0.218°]` | `1.053x [1.046x, 1.059x]` |
| `Spin3_ParallelScan` vs. `InEKF_Residual_MLP` | `stress_shift` | `-0.036° [-0.068°, -0.004°]` | `0.991x [0.983x, 0.999x]` |
| `Spin3_GravityFusion` vs. `InEKF` | `nominal` | `+0.184° [+0.152°, +0.217°]` | `1.182x [1.152x, 1.215x]` |
| `Spin3_GravityFusion` vs. `InEKF` | `ood_so3` | `+0.184° [+0.152°, +0.217°]` | `1.182x [1.152x, 1.215x]` |
| `Spin3_GravityFusion` vs. `InEKF` | `stress_shift` | `+0.112° [+0.095°, +0.128°]` | `1.031x [1.026x, 1.035x]` |
| `Spin3_GravityFusion` vs. `InEKF_Residual_MLP` | `stress_shift` | `-0.117° [-0.153°, -0.078°]` | `0.970x [0.961x, 0.980x]` |

## 5. Bit-Exact Projection Quantization Audit (`R2 Log8` vs. `FP8-E4M3` vs. `INT8`)

All `nn.Linear` / `nn.Conv1d` weights and per-step input activations quantized using repository encoders (`qat_log8.log8_dequant`, `fp8_e4m3_dequant`, `int8_sym_dequant`); unit quaternion state normalized in FP32.

| Model | Regime | `FP32` (`deg`) | `R2 Log8` (`deg` / `% Δ`) | `FP8-E4M3` (`deg` / `% Δ`) | `INT8` (`deg` / `% Δ`) |
|---|---|---:|---:|---:|---:|
| `Spin3_ParallelScan` | `nominal` | `1.127°` | `1.129°` (`+0.16%`) | `1.131°` (`+0.31%`) | `1.128°` (`+0.06%`) |
| `Spin3_ParallelScan` | `ood_so3` | `1.127°` | `1.129°` (`+0.16%`) | `1.131°` (`+0.31%`) | `1.128°` (`+0.06%`) |
| `Spin3_ParallelScan` | `stress_shift` | `3.846°` | `3.846°` (`-0.01%`) | `3.845°` (`-0.03%`) | `3.846°` (`+0.00%`) |
| `Spin3_GravityFusion` | `nominal` | `1.196°` | `1.194°` (`-0.16%`) | `1.202°` (`+0.49%`) | `1.196°` (`-0.03%`) |
| `Spin3_GravityFusion` | `ood_so3` | `1.196°` | `1.194°` (`-0.16%`) | `1.202°` (`+0.49%`) | `1.196°` (`-0.03%`) |
| `Spin3_GravityFusion` | `stress_shift` | `3.766°` | `3.766°` (`+0.00%`) | `3.765°` (`-0.01%`) | `3.765°` (`-0.01%`) |
| `InEKF_Residual_MLP` | `nominal` | `1.543°` | — | — | `1.541°` (`-0.15%`) |
| `InEKF_Residual_MLP` | `ood_so3` | `1.869°` | — | — | `1.877°` (`+0.40%`) |
| `InEKF_Residual_MLP` | `stress_shift` | `3.882°` | — | — | `3.880°` (`-0.05%`) |

## 6. Parallel `O(log T)` Scan vs. Sequential `O(T)` Single-Core CPU Throughput (`B = 16`)

| Sequence Length | Scan Kernel `O(log T)` vs `O(T)` (`ms`) | Kernel Speedup | Full `Spin3_ParallelScan` (`ms` / `kSteps/s`) | `FrameAligned_GRU` (`ms`) | Batched `InEKF` (`ms`) | Max Parallel-vs-Seq Parity Diff |
|---:|---:|---:|---:|---:|---:|---:|
| `1024` | `120.59` vs `174.50 ms` | **`1.45x`** | `218.38 ms` (`75.0 kSteps/s`) | `561.94 ms` (`2.57x` slower) | `1485.04 ms` (`6.80x` slower) | `0.00004°` |
| `4096` | `619.95` vs `691.58 ms` | **`1.12x`** | `1038.85 ms` (`63.1 kSteps/s`) | `2263.22 ms` (`2.18x` slower) | `5982.14 ms` (`5.76x` slower) | `0.00057°` |

## 7. Classical Filter Train-Only Tuning & Trial SHA-256 Provenance

- **Tuned `Madgwick` (on `TRAIN_TRIALS` only):** `beta = 0.018` (`train_mean_deg = 2.2256°`).
- **Tuned `InEKF` (on `TRAIN_TRIALS` only):** `{"sigma_g": 0.015, "sigma_bg": 0.003, "sigma_a": 10.0, "k_acc": 40.0, "p0_att": 0.0001, "p0_bg": 6.4e-05}` (`train_mean_deg = 2.2269°`).

### Physical Interpretation (Zero Hype)

1. **Why Classical `InEKF` / `InEKF + Residual MLP` Wins Closed-Loop Attitude Estimation:** Pure `O(log T)` parallel scan (`Spin3_ParallelScan`) crushes both `GRU` and `FrameAligned_GRU` under unseen OOD 3D `SO(3)` sensor/world rotations (zero equivariance penalty vs. catastrophic coordinate failure in `GRU`s) and executes substantially faster than sequential `O(T)` recurrences (`GRU` and `InEKF`). However, in 6-DoF inertial navigation, any open-loop `O(log T)` body-frame scan `q_t = q_0 (x) u_1 (x) ... (x) u_t` lacks step-by-step closed-loop world-gravity innovation feedback `a_t - R(q_{t|t-1})^T g_ENU`. Over `T = 1024..4096` steps under unseen turn-on gyro bias and random-walk drift, closed-loop 6-state `InEKF` (and `InEKF + Residual MLP` / sequential `Spin3_GravityFusion`) directly observes inclination error against gravity and drives roll/pitch drift down continuously.
2. **Decision Discipline:** Per the pre-registered `KT-4` rule, we record **`STOP_CLASSICAL_INEKF_WINS`** for pitching `Spin(3)` parallel scan as a replacement for classical aerospace attitude EKFs. `F_su2_spinor + M_reset + quat_to_so3_6d` retains a genuine structural advantage **only** where `O(log T)` parallel sequence prefill + exact `SO(3)` equivariance are required over neural `GRU` baselines — **not** as a standalone replacement for closed-loop `InEKF`.

### Dataset Trial Manifest (`SHA-256` Verified)

| Trial | Split | Samples (`Valid`) | SHA-256 (`first 24 hex`) |
|---|---|---:|---|
| `01_undisturbed_slow_rotation_A` | `train` | `56,940` (`56,778`) | `ad2cec0390a279953084e1de...` |
| `04_undisturbed_slow_rotation_with_breaks_A` | `train` | `60,861` (`60,648`) | `e414276dc54fd01337a9d26b...` |
| `06_undisturbed_fast_rotation_A` | `train` | `56,380` (`56,074`) | `61cb32774b40c33d16a172db...` |
| `08_undisturbed_fast_rotation_with_breaks_A` | `train` | `55,358` (`55,104`) | `18f754d90fc4442dd9b01e11...` |
| `10_undisturbed_slow_translation_A` | `train` | `55,409` (`55,367`) | `eee6293f1d0aaf8d0ac025b8...` |
| `15_undisturbed_fast_translation_A` | `train` | `52,556` (`52,470`) | `4290740d09dc3e055dd3cc93...` |
| `17_undisturbed_fast_translation_with_breaks_A` | `train` | `60,494` (`60,228`) | `56e5c9d8cd91ffea47d2cf51...` |
| `19_undisturbed_slow_combined_240s` | `train` | `88,071` (`85,552`) | `7568c31fb6fabfb23a2db40f...` |
| `21_undisturbed_fast_combined` | `train` | `53,612` (`51,386`) | `cb7be66ffc50d7d2b23abaf7...` |
| `02_undisturbed_slow_rotation_B` | `test_nominal` | `53,240` (`51,534`) | `2ab69f86aab5fcc018399068...` |
| `05_undisturbed_slow_rotation_with_breaks_B` | `test_nominal` | `59,212` (`57,203`) | `70957bc3e0755c1952115f2b...` |
| `07_undisturbed_fast_rotation_B` | `test_nominal` | `52,518` (`50,924`) | `bc1ed36ec3f8d279a3b81078...` |
| `09_undisturbed_fast_rotation_with_breaks_B` | `test_nominal` | `53,711` (`53,010`) | `355a8bca7c89ba3012a2bad9...` |
| `11_undisturbed_slow_translation_B` | `test_nominal` | `54,214` (`51,538`) | `4a78ec3dd01988c065c53eb3...` |
| `16_undisturbed_fast_translation_B` | `test_nominal` | `53,392` (`50,124`) | `fc97a89ca41c03b7f86793c2...` |
| `22_undisturbed_fast_combined_240s` | `test_nominal` | `87,364` (`85,789`) | `433ea95d17ec5f4e3dbd6615...` |
| `24_disturbed_tapping_A` | `test_disturbed` | `57,746` (`52,922`) | `1246fed1680a882a5f4d0dc2...` |
| `25_disturbed_tapping_B` | `test_disturbed` | `56,494` (`51,649`) | `38326275bd24d350ce188e86...` |
| `26_disturbed_phone_vibration_A` | `test_disturbed` | `57,141` (`53,197`) | `545dda7c8b00548cfa476d53...` |
| `27_disturbed_phone_vibration_B` | `test_disturbed` | `54,952` (`51,769`) | `981473c114256006d74c7513...` |
| `39_disturbed_mixed` | `test_disturbed` | `102,678` (`100,958`) | `f3a1b28627ae75bdc6dfb1d1...` |
