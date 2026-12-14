# $10 RunPod Multi-GPU Continuous Multiplication-Free EML Campaign Report

- **Collated At (UTC):** `2026-12-14T02:45:21.382890+00:00`
- **Total RunPod Spend:** **`$1.9321`** (Hard Watchdog Cap: `$9.50`)
- **Total GPU-Hours / Wall-Clock:** `2.0144 GPU-hrs` (`120.98 min` wall-clock)
- **All Pods Stopped / Auto-Terminated Verified:** **`True`**
- **Downloaded High-Res Multiplication-Free PPM Renders:** `4`

## Per-Pod Execution Summary

| Role | Pod ID | GPU | Minutes | Cost (USD) | Exit Code | Artifacts Pulled |
| :--- | :--- | :--- | ---: | ---: | ---: | :--- |
| `eml-lm-cuda` | `fmy00qt20g43qg` | NVIDIA GeForce RTX 4090 | 120.86 | `$1.7928` | `None` | `True` |
| `rtx-1080p` | `7dotuxixbbehrg` | NVIDIA GeForce RTX 4090 | 0.64 | `$0.0095` | `0` | `True` |
| `jepa-mpc-v2` | `v7kzdksgr0p3dt` | NVIDIA GeForce RTX 4090 | 1.05 | `$0.0156` | `0` | `True` |
| `gr-syzygy-a100-fp64` | `sjdidl7coo5a3e` | NVIDIA L40S | 0.0 | `$0.0` | `0` | `True` |

## Role Artifact Inventory

- **`eml-lm-cuda`**: `exp1_continuous_eml_lm_v2_runpod_cuda.json`
- **`rtx-1080p`**: `continuous_emlrs_summary.json`, `exp3_continuous_rtx_tiled_summary.json`
- **`jepa-mpc-v2`**: `exp2_jepa_stochastic_mpc_v2_summary.json`, `exp4_hardware_lns_stress_summary.json`, `exp5_gate0_positive_cone_audit.json`
- **`gr-syzygy-a100-fp64`**: `continuous_emlrs_summary.json`, `exp6_gr_joint_diff_guard_v2_summary.json`

---

## Key Empirical Findings from the 06:00 AM RunPod Multi-GPU Run

### 1. Continuous Multiplication-Free `EML-LM v2` at Scale (`d_model=128, n_heads=4, n_layers=2, n_ctx=32, 60k episodes` on `RTX 4090` CUDA)

- **Exp 1 Pure-EML Circuit (`15,380` gates):** Trained `520` steps in **`1.98 s` (`424.09 M` pure-EML fwd+bwd gate-evals/s)**, reaching `100.00%` train / `98.81%` continuous-jittered val accuracy (`3/3` exact autoregressive equation rollouts).
- **Exp 1 v2 Compositional 3-Head CUDA Scaling (`12,000` steps × `batch=128` per head):**

| Evaluation Split (`n_ctx=32`) | Backoff n-Gram Lookup | Dense `Linear` (`W @ h`) Control | **4-Way Signed `LSE` (`signed4`, `0` `*`)** | **2-Way Tropical `LSE` (`tropical2`, `0` `*`)** |
| :--- | ---: | ---: | ---: | ---: |
| **IID Variable Binding** | `62.35%` | `99.84%` (`0.0072` nats) | **`99.84%` (`0.0059` nats)** | `99.57%` (`0.0117` nats) |
| **Extrapolation to `k=7` Distractors** | `37.23%` | `99.89%` (`0.0038` nats) | **`99.91%` (`0.0052` nats)** | `99.80%` (`0.0078` nats) |
| **Unseen Variable Names (`j, k`)** | `45.59%` | `83.90%` (`0.6188` nats) | `85.77%` (`0.5607` nats) | **`86.22%` (`0.6711` nats)** |
| **`3×` Time Dilation / `1/3×` Compression** | `62.35%` | `99.84%` / `99.84%` (`0.00%` drop) | **`99.84%` / `99.85%` (`0.00%` drop)** | `99.59%` / `99.57%` (`0.00%` drop) |
| **Held-Out `(name, digit)` Pairs (`(n+d)%7==3`, never trained!)** | `0.00%` | `21.32%` (`3.7781` nats) | **`68.42%` (`1.6586` nats — `3.21×` linear!)** | **`90.24%` (`0.4430` nats — `4.23×` linear!)** |

### 2. Full HD `1080p` (`1920×1080`) Multiplication-Free Continuous `EML-RTX` (`RTX 4090` CUDA NVRTC)

- **`256×256` (`65,536` rays, `32` 3D Gaussians, `top_k=5`):**
  - CUDA `fp64` (`cuda_nvrtc`): `402.53 ms` (**`2.99 Billion EML gates/s`**)
  - Native CUDA `gpu_fp32_sfu` + `54×` register slot reuse: **`49.01 ms` (`20.4 FPS`, `24.53 Billion EML gates/s`, `108.17 dB` PSNR vs `fp64`)**
- **Full HD `1920×1080` (`2,073,600` continuous 3D rays = `38.04 Billion` pure-EML gates, `0` multiplications):**
  - Rendered in **`1.362 seconds` (`27.93 Billion EML gates/s`)** — **`$0.00034` (`0.034¢`) per 1080p frame**!
  - Saved locally at `experiments/runpod_results/rtx-1080p/exp3_rtx_1080p_32gaussians.ppm` (`6.0 MB`).

### 3. Hardened Stochastic Continuous `EML-JEPA` Robot MPC v2 & `644.5M`-Gate Audit (`RTX 4090` CUDA NVRTC)

- **130 Hz Real-Time GPU Planning:** 2-segment chained CUDA `continuous_jepa_rollout` took **`7.47–7.76 ms/tick`** (`5.1×` faster than local Radeon Vulkan).
- **`100.0%` (`50/50`) Collision-Free Goal Arrival** across all 5 adversarial robotics suites (nominal, Gaussian+impulse noise, `2.2×` mass/drag mismatch, dynamic moving obstacles, and symmetric corridor traps; worst obstacle clearance `+0.160`).
- **Gate-0 & LNS Hardware Audit:** `0 / 644,500,000` pole violations across `100,000` adversarial continuous inputs (`90.83%` failure rate on naive un-syzygized `ln(1 - exp(-tau))`).

### 4. Joint Differential JEPA-Syzygy 4D General Relativity Guard v2 (`NVIDIA L40S` CUDA NVRTC)

- `A100` stock was 0 at 06:08 AM IST; runner automatically provisioned `NVIDIA L40S` (`48 GB`, `cuda_nvrtc`), achieving **`1.70–2.11 Billion EML gates/s` in exact `fp64`** (`max_err = 4.44e-15` vs CPU).
- **`0.0%` False-Positive Rate** across `3,840` clean Kerr, Toroidal Bounce, and Wave-BKL spacetime frames, **`100.0%` True-Positive Detection** on both off-manifold faults and manifold-tangential stealth attacks (`0.627 s` total runtime).
