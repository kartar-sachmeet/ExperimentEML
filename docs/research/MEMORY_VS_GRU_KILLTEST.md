# Memory-vs-GRU Kill-Test: Step 1 Algebraic Gate, Step 2 Paired Scope-Inversion & Collision Suite, and Bonus A_5 Check

- **Date:** 2026-12-26 · **Spend:** `$0.00` (100% local CPU, `torch 2.16.0+cpu`)
- **Total Wall Time:** `1463.5 s` across `14` single-threaded CPU workers
- **Pre-Registered Verdict:** **`STOP_HARD_BYPASS_ADVANCEMENT`** (`step1_pass=True`, `step2_pass=False`)
- **Config:** `seeds=[101, 202, 303]`, `T_train=32`, `steps=1000`, `batch_size=64`, `AdamW` cosine `0.006 -> 0.0001` (`warmup=50`), `T_eval=[32, 256, 512]`, `N_pairs=1024` fresh value-swapped pairs per seed per length (`2,048` seqs/seed/length), final-answer loss only.
- **Machine Ledger:** [`MEMORY_VS_GRU_KILLTEST.json`](MEMORY_VS_GRU_KILLTEST.json)

## 1. Step 1 — Zero-Training Algebraic Gate (`16`-Wide Head, `S e_1 = 3`, `S e_2 = 8`)

| Check | Observed | Expected / Requirement | Status |
|---|---|---|---|
| Carbon OLD unfactorized overwrite (`gamma=0.5, beta=beta_w=1, v=8`) | `S' e_1 = 6.5`, `S' e_2 = 4.0` | Falsification witness: `6.5 != 8.0` | **FALSIFIED (CONFIRMED)** |
| Carbon OLD instability (`gamma=0.5, beta=2, beta_w=0`) | `S' e_1 = -4.5` (`-1.5x`) | Confirmed `-1.5x` amplification | **CONFIRMED** |
| Hard-Bypass GDN exact write (`g=1, gamma=0.5, eta=1, k=e_1, v=8`) | `(8.0, 4.0)` | Exact `(8.0, 4.0)` | **PASS** |
| Hard-Bypass GDN exact ignore (`g=0`, normal & adversarial) | `[3.0, 8.0]` / `[3.0, 8.0]` | Bit-exact `(3.0, 8.0)` (`S' == S`) | **PASS** |
| Hard-Bypass GDN reflection (`g=1, gamma=1, eta=2, v=0`) | `e_1`: `[-3.0, 8.0]`; swap: `[8.0, 3.0]`; `||S'||_F = 8.544003745318` | Exact norm preservation (`8.544003745318`) | **PASS** |
| Zero-key diagnostic (`k=0, g=1, gamma=0.5, eta=1`) | finite=`True`, `(1.5, 4.0)` | Finite pure decay `(1.5, 4.0)` | **PASS** |
| Overlapping-key diagnostic (`k=(e_1+e_2)/sqrt(2), j=e_2`) | `S' k = 8.0`, interference on `j` = `2.906854249492` | Exact match to `eta (v - gamma S k)(k^T j) = 2.906854249492` | **PASS** |

## 2. Step 2 — 3-Seed Paired Scope-Inversion & Collision Kill-Test (Joint Exact %, Both Swap Partners Required)

All learned models share identical token embeddings (`d_emb=64`), identical final-step readout (`LayerNorm -> Linear(d, 2)`), final-answer-only cross-entropy loss, identical training streams per `(regime, seed)`, and held-out order patterns. Matrix arms (`Hard-Bypass GDN`, `Soft GDN`, `2-Factor DeltaProduct`) are identical across Track A and Track B; `GRU` and `B5` are resized separately for Track A (equal-param `<50K`) and Track B (equal BF16 state bytes, param cap lifted).

### 2A. Orthogonal Regime: `K2_orthogonal_4x16` (`K_active=2`, `4x16` GDN = `1024` scalars = `2048 B` BF16)

#### Track A — Equal-Param (`< 50K`)

| Arm | Params | State (Scalars / BF16 B) | Train s | T=32 Joint % | T=256 Joint % (per seed) | T=512 Joint % (per seed) | T=512 Neutral-Only |
|---|---:|---:|---:|---:|---:|---:|---:|
| `hard_bypass_gdn` | `14,414` | `1024` / `2048 B` | 324.7 | 100.00% | **12.47%** `(10.0, 14.8, 12.6)` | **14.00%** `(9.7, 16.7, 15.6)` | 86.78% |
| `soft_gdn` | `14,154` | `1024` / `2048 B` | 338.1 | 100.00% | **16.54%** `(15.5, 20.9, 13.2)` | **18.59%** `(14.9, 23.5, 17.3)` | 0.00% |
| `deltaproduct_2` | `22,734` | `1024` / `2048 B` | 604.5 | 100.00% | **23.54%** `(25.9, 22.9, 21.9)` | **25.52%** `(25.1, 25.1, 26.4)` | 0.46% |
| `gru` | `14,674` | `42` / `84 B` | 69.2 | 100.00% | **19.14%** `(20.3, 23.9, 13.2)` | **21.48%** `(19.6, 29.4, 15.4)` | 35.35% |
| `b5` | `14,432` | `101` / `202 B` | 94.3 | 100.00% | **23.80%** `(14.4, 13.0, 44.0)` | **20.83%** `(12.5, 15.8, 34.2)` | 16.80% |
| `exact_dictionary_oracle` | `0` | `2` / `4 B` | 0.0 | 100.00% | **100.00%** `(100.0, 100.0, 100.0)` | **100.00%** `(100.0, 100.0, 100.0)` | 100.00% |

#### Track B — Equal-State (`2048 B` BF16, Param Cap Lifted)

| Arm | Params | State (Scalars / BF16 B) | Train s | T=32 Joint % | T=256 Joint % (per seed) | T=512 Joint % (per seed) | T=512 Neutral-Only |
|---|---:|---:|---:|---:|---:|---:|---:|
| `hard_bypass_gdn` | `14,414` | `1024` / `2048 B` | 324.7 | 100.00% | **12.47%** `(10.0, 14.8, 12.6)` | **14.00%** `(9.7, 16.7, 15.6)` | 86.78% |
| `soft_gdn` | `14,154` | `1024` / `2048 B` | 338.1 | 100.00% | **16.54%** `(15.5, 20.9, 13.2)` | **18.59%** `(14.9, 23.5, 17.3)` | 0.00% |
| `deltaproduct_2` | `22,734` | `1024` / `2048 B` | 604.5 | 100.00% | **23.54%** `(25.9, 22.9, 21.9)` | **25.52%** `(25.1, 25.1, 26.4)` | 0.46% |
| `gru` | `994,178` | `1024` / `2048 B` | 1172.9 | 100.00% | **40.69%** `(53.0, 44.6, 24.4)` | **31.28%** `(51.0, 41.0, 1.9)` | 80.92% |
| `b5` | `138,114` | `1024` / `2048 B` | 847.5 | 100.00% | **26.59%** `(22.4, 20.0, 37.4)` | **27.93%** `(21.7, 23.2, 38.9)` | 32.55% |
| `exact_dictionary_oracle` | `0` | `2` / `4 B` | 0.0 | 100.00% | **100.00%** `(100.0, 100.0, 100.0)` | **100.00%** `(100.0, 100.0, 100.0)` | 100.00% |

*Hard-Bypass GDN learned hard gate `P(g=1)` mean across seeds (`K2_orthogonal_4x16`):* `ACCEPT=0.750`, `IGNORE=0.729`, `NEUTRAL=0.229`, `QUERY=0.708`.

### 2B. Forced Key-Collision Regime: `K12_collision_2x8` (`K_active=12 > d_head=8`, `2x8` GDN = `128` scalars = `256 B` BF16)

#### Track A — Equal-Param (`< 50K`)

| Arm | Params | State (Scalars / BF16 B) | Train s | T=32 Joint % | T=256 Joint % (per seed) | T=512 Joint % (per seed) | T=512 Neutral-Only |
|---|---:|---:|---:|---:|---:|---:|---:|
| `hard_bypass_gdn` | `7,672` | `128` / `256 B` | 118.1 | 80.34% | **34.51%** `(34.1, 30.4, 39.1)` | **27.96%** `(29.5, 23.7, 30.7)` | 81.19% |
| `soft_gdn` | `7,542` | `128` / `256 B` | 111.5 | 80.21% | **32.65%** `(35.0, 30.5, 32.5)` | **29.46%** `(27.8, 29.2, 31.3)` | 56.31% |
| `deltaproduct_2` | `9,752` | `128` / `256 B` | 190.4 | 79.59% | **35.16%** `(36.1, 37.2, 32.1)` | **30.34%** `(27.6, 33.2, 30.2)` | 53.52% |
| `gru` | `7,803` | `15` / `30 B` | 64.6 | 77.77% | **26.20%** `(22.6, 32.4, 23.6)` | **24.93%** `(23.3, 29.7, 21.8)` | 61.00% |
| `b5` | `7,716` | `27` / `54 B` | 55.3 | 77.60% | **31.84%** `(26.2, 35.4, 33.9)` | **30.08%** `(24.1, 34.5, 31.6)` | 73.24% |
| `exact_dictionary_oracle` | `0` | `12` / `24 B` | 0.0 | 100.00% | **100.00%** `(100.0, 100.0, 100.0)` | **100.00%** `(100.0, 100.0, 100.0)` | 100.00% |

#### Track B — Equal-State (`256 B` BF16, Param Cap Lifted)

| Arm | Params | State (Scalars / BF16 B) | Train s | T=32 Joint % | T=256 Joint % (per seed) | T=512 Joint % (per seed) | T=512 Neutral-Only |
|---|---:|---:|---:|---:|---:|---:|---:|
| `hard_bypass_gdn` | `7,672` | `128` / `256 B` | 118.1 | 80.34% | **34.51%** `(34.1, 30.4, 39.1)` | **27.96%** `(29.5, 23.7, 30.7)` | 81.19% |
| `soft_gdn` | `7,542` | `128` / `256 B` | 111.5 | 80.21% | **32.65%** `(35.0, 30.5, 32.5)` | **29.46%** `(27.8, 29.2, 31.3)` | 56.31% |
| `deltaproduct_2` | `9,752` | `128` / `256 B` | 190.4 | 79.59% | **35.16%** `(36.1, 37.2, 32.1)` | **30.34%** `(27.6, 33.2, 30.2)` | 53.52% |
| `gru` | `79,106` | `128` / `256 B` | 145.4 | 80.05% | **35.48%** `(35.5, 33.0, 37.9)` | **32.52%** `(30.6, 34.5, 32.5)` | 49.15% |
| `b5` | `21,250` | `128` / `256 B` | 131.6 | 80.14% | **35.38%** `(40.4, 38.9, 26.9)` | **32.65%** `(36.4, 36.7, 24.8)` | 74.15% |
| `exact_dictionary_oracle` | `0` | `12` / `24 B` | 0.0 | 100.00% | **100.00%** `(100.0, 100.0, 100.0)` | **100.00%** `(100.0, 100.0, 100.0)` | 100.00% |

*Hard-Bypass GDN learned hard gate `P(g=1)` mean across seeds (`K12_collision_2x8`):* `ACCEPT=0.257`, `IGNORE=0.597`, `NEUTRAL=0.083`, `QUERY=0.556`.

## 3. Pre-Registered Pass / Die Gate Audit

| Gate Slice | `Hard-Bypass GDN` (seeds) | Key Criterion Checks | Pass? |
|---|---|---|---|
| `K2_orthogonal_4x16__track_a_equal_param` `T256` | `[9.961, 14.844, 12.598]` | `>=95%`: False · `vs GRU >=+15pp`: False `[-10.351, -9.082, -0.586]` · `vs B5 >=+10pp`: False `[-4.394, 1.856, -31.445]` · `> Soft GDN`: False `[-5.566, -6.054, -0.586]` · `> DeltaProduct-2`: False `[-15.918, -8.008, -9.277]` | **FAIL** |
| `K2_orthogonal_4x16__track_a_equal_param` `T512` | `[9.668, 16.699, 15.625]` | `>=95%`: False · `vs GRU >=+15pp`: False `[-9.961, -12.696, 0.195]` · `vs B5 >=+10pp`: False `[-2.832, 0.879, -18.555]` · `> Soft GDN`: False `[-5.273, -6.836, -1.66]` · `> DeltaProduct-2`: False `[-15.43, -8.399, -10.742]` | **FAIL** |
| `K2_orthogonal_4x16__track_b_equal_state` `T256` | `[9.961, 14.844, 12.598]` | `>=95%`: False · `vs GRU >=+15pp`: False `[-43.066, -29.785, -11.816]` · `vs B5 >=+10pp`: False `[-12.402, -5.176, -24.804]` · `> Soft GDN`: False `[-5.566, -6.054, -0.586]` · `> DeltaProduct-2`: False `[-15.918, -8.008, -9.277]` | **FAIL** |
| `K2_orthogonal_4x16__track_b_equal_state` `T512` | `[9.668, 16.699, 15.625]` | `>=95%`: False · `vs GRU >=+15pp`: False `[-41.309, -24.317, 13.77]` · `vs B5 >=+10pp`: False `[-12.012, -6.543, -23.242]` · `> Soft GDN`: False `[-5.273, -6.836, -1.66]` · `> DeltaProduct-2`: False `[-15.43, -8.399, -10.742]` | **FAIL** |
| `K12_collision_2x8` `T256` | `[34.082, 30.371, 39.062]` | `vs Soft GDN >=+2pp`: False `[-0.879, -0.098, 6.542]` · `vs DeltaProduct-2 >=+2pp`: False `[-2.051, -6.836, 6.933]` · `vs GRU(A/B)`: `[11.523, -2.051, 15.429]` / `[-1.465, -2.637, 1.171]` | **FAIL** |
| `K12_collision_2x8` `T512` | `[29.492, 23.73, 30.664]` | `vs Soft GDN >=+2pp`: False `[1.66, -5.469, -0.684]` · `vs DeltaProduct-2 >=+2pp`: False `[1.855, -9.473, 0.488]` · `vs GRU(A/B)`: `[6.152, -5.958, 8.887]` / `[-1.074, -10.743, -1.856]` | **FAIL** |

## 4. Bonus `$0` Geometry Diagnostic — Non-Abelian `A_5` (`60` States, Order-5 Cycles + `M_reset`)

Standalone geometry check (clearly separated from Step 2 text/memory gates): tests continuous unit-quaternion `F_su2_spinor + M_reset + quat_to_so3_6d` against `GRU` and `Soft GDN` on `A_5` (`<a=(0 1 2), b=(0 1 2 3 4)>` + `RESET`, `T_train=32 -> T_eval={32, 256, 512}`, `3` seeds). Reports both reset-inclusive (`p_reset=0.05`) and pure reset-free (`p_reset=0.0`) final-state accuracy.

| Arm | Params | State (BF16 B) | T=32 (w/ reset) | T=256 (w/ reset) | T=512 (w/ reset) | T=256 (no reset) | T=512 (no reset) |
|---|---:|---:|---:|---:|---:|---:|---:|
| `F_su2_spinor_M_reset` | `11,284` | `32` (`64 B`) | 100.00% | **100.00%** `(100.0, 100.0, 100.0)` | **100.00%** `(100.0, 100.0, 100.0)` | 100.00% | 99.94% |
| `A5_gru` | `11,372` | `36` (`72 B`) | 99.74% | **98.70%** `(99.6, 98.0, 98.4)` | **98.24%** `(99.4, 97.3, 98.0)` | 47.53% | 26.30% |
| `A5_soft_gdn` | `11,188` | `128` (`256 B`) | 25.85% | **26.17%** `(27.5, 26.2, 24.8)` | **26.04%** `(25.8, 28.3, 24.0)` | 2.08% | 2.02% |

## 5. Mechanistic Diagnosis & Honest Decision

1. **Verdict — `STOP_HARD_BYPASS_ADVANCEMENT` (do NOT advance to Step 3):**
   - **Step 1 PASSED 100%:** Carbon's old unfactorized rule is confirmed falsified (`6.5 != 8.0` overwrite; `-1.5x` amplification at `beta=2, gamma=0.5`), while factorized Hard-Bypass GDN hits exact `(8.0, 4.0)` write, bit-exact `(3.0, 8.0)` ignore, exact norm-preserving reflection (`||S'||_F = 8.544003745318`), finite zero-key decay, and exact `k^T j` overlapping-key interference (`2.906854249492`).
   - **Step 2 FAILED 6/6 pre-registered gate slices:** On the primary `T=256` & `T=512` mixed neutral + `IGNORE` distractor streams (`N_pairs=1,024` value-swapped pairs/seed/length, both partners required correct), `Hard-Bypass GDN` collapses to **`12.47% / 14.00%`** on `K=2` (losing to `Soft GDN` `16.54% / 18.59%`, `2-Factor DeltaProduct` `23.54% / 25.52%`, Track A `GRU` `19.14% / 21.48%`, Track B `GRU` `40.69% / 31.28%`, and `B5` `23.80–26.59% / 20.83–27.93%`) and **`34.51% / 27.96%`** on `K=12` (failing the `>= +2.0 pp` collision margin over `Soft GDN` and `2-Factor DeltaProduct` and trailing Track B `GRU` `35.48% / 32.52%` and `B5` `35.38% / 32.65%`).
2. **Exact Mechanistic Cause (Separated by `T=512 Neutral-Only` Diagnostic + Gate Open Rates):**
   - On **pure neutral filler** (`T=512 Neutral-Only`, zero `IGNORE` distractors in `31..510`), `Hard-Bypass GDN` *does* preserve stored state dramatically better than soft baselines: **`86.78%` vs `Soft GDN` `0.00%` and `DeltaProduct-2` `0.46%`** on `K=2`, and **`81.19%`** (zero degradation from `80.34%` at `T=32`!) vs `Soft GDN` `56.31%`, `DeltaProduct-2` `53.52%`, and `GRU` `61.00% / 49.15%` on `K=12`.
   - **Why it still died under `IGNORE` distractors:** Gate telemetry shows `Hard-Bypass GDN` closed its hard gate on high-frequency `NEUTRAL` tokens (`P(g=1) = 0.229` on `K=2`, `0.083` on `K=12`), **but left `IGNORE` open (`P(g=1) = 0.729` on `K=2`, `0.597` on `K=12`)**. With only final-answer supervision at `T_train=32` (where `IGNORE` occurs only `1–2` times per key), STE had no incentive to push `g(IGNORE)` below `0.5`; instead it masked isolated `IGNORE` writes at `T=32` via small `eta` or value cancellation, which breaks completely when `IGNORE` distractors repeat across `224–480` out-of-distribution steps.
   - **Conclusion for Memory Track:** Adding an unregularized binary STE bypass gate `g_t in {0,1}` to factorized GDN does **not** solve scope-inverted `IGNORE` distractors under length generalization from final-answer loss alone. Any future retry would first have to explain how `g(IGNORE) -> 0` is induced reliably without leaking scope labels or failing on short-context training.
3. **Standalone Geometry Finding (`A_5`, Strictly Separate from Step 2 Text/Memory):**
   - Continuous unit-quaternion `F_su2_spinor + M_reset + quat_to_so3_6d` (`11,284` params, `64 B` BF16 state, `O(log T)` associative parallel scan, `||q_t|| == 1` everywhere) achieved **`100.00%` on `3/3` seeds** at `T=32, 256, 512` with resets (`p_reset=0.05`) and **`100.00%` (`T=256`) / `99.94%` (`T=512`)** with **zero resets** (`p_reset=0.0`), beating matched-parameter `GRU` (`26.30%` no-reset at `T=512`, **`+73.64 pp`**) and `Soft GDN` (`2.02%` no-reset at `T=512`, **`+97.92 pp`**). Per consensus, this remains scoped strictly to 3D rotational geometry (`Spin(3)` / `SO(3)` kinematics), with zero text-LM claims.
