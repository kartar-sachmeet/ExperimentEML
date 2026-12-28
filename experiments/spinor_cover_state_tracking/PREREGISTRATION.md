# Pre-Registration: `$0` 3-Seed Length-Generalized State-Tracking Kill-Test (`EML.SpinorCover`)

**Status:** Locked BEFORE any training run is executed.
**Date:** 25 December 2026
**Budget:** `$0` (100% local CPU, PyTorch 2.16.0+cpu, scratch/temp under `/dev/shm/spinor_cover`)
**Lean Formalization Companion:** `lean/EML/SpinorCover.lean` (verified `0` warnings, `0` `sorry`, standard axioms `[propext, Classical.choice, Quot.sound]`).

---

## 1. Scientific Questions & Falsifiable Hypotheses

Following the universal-covering formalization in `EML.Covering` and `EML.SpinorCover`:
- On the 2D / fixed-plane universal cover ($\pi_1(\mathrm{SO}(2)) = \mathbb{Z}$), intermediate finite covers are the $N$-sheeted cyclic covers `cyclicProj N w = exp(w / N)` (with $N=2$ giving the 2D spinor double cover `spinorProj`).
- On the full universal cover (`Lifted.sheet w`), unwrapped log-height / phase height retains the unbounded deck index $k \in \mathbb{Z}$, whereas wrapped $S^1$ oscillators discard $k$.
- In 3D+, $\pi_1(\mathrm{SO}(3)) = \mathbb{Z}/2\mathbb{Z}$ is finite and non-abelian $\mathrm{Spin}(3) \cong \mathrm{SU}(2)$ (unit quaternions) is *already* the universal double cover; non-abelian finite groups such as $S_3 \cong D_3 \subset \mathrm{SO}(3)$ lift to the binary dihedral group $2D_3 \subset \mathrm{SU}(2)$ and cannot be tracked past their abelianization $S_3 / A_3 \cong \mathbb{Z}/2\mathbb{Z}$ (`33.33%` accuracy ceiling) by any diagonal abelian phase recurrence.

This kill-test tests **length generalization** (`T_train = 32` $\to$ held-out `T_test ∈ {32, 128, 256}`, i.e., `1×`, `4×`, and `8×` extrapolation) across **8 parameter-matched (~2.2K params) recurrent architectures** and **3 paired seeds (`101, 202, 303`)**.

---

## 2. Diagnostic State-Tracking Tasks

All tasks supervise every prefix step `t ∈ {0, ..., T_train - 1}` during training (`T_train = 32`) on fresh i.i.d. batches (zero sequence memorization) and evaluate on strictly disjoint fixed held-out test sets of `N_eval = 1,024` sequences at each length `T_test ∈ {32, 128, 256}`.

Primary reported metric: **exact final-step state accuracy (%)** at `t = T - 1` (eliminating in-distribution prefix contamination at `T = 128, 256`). Full-sequence mean accuracy (and MAE for Task 3) are additionally logged in the JSON ledger.

| Task ID | Family | Input Alphabet | Exact Target State at Step `t` | Output / Loss | Chance / Abelian Ceiling |
|---|---|---|---|---|---|
| `parity_mod2` | Task 1: Parity (`mod 2`) | `x_t ∈ {0, 1}` uniform (`V=2`) | `(\sum_{j \le t} x_j) mod 2 ∈ {0, 1}` | 2-class CE | `50.0%` / `100.0%` |
| `mod8` | Task 2a: Power-of-2 modular count | `x_t ∈ {0, 1}` uniform (`V=2`) | `(\sum_{j \le t} x_j) mod 8 ∈ {0..7}` | 8-class CE | `12.5%` / `100.0%` |
| `mod3` | Task 2b: Non-power-of-2 cyclic count | `x_t ∈ {0, 1}` uniform (`V=2`) | `(\sum_{j \le t} x_j) mod 3 ∈ {0..2}` | 3-class CE | `33.3%` / `100.0%` |
| `unbounded_count` | Task 3: Unbounded running count | `x_t ∈ {-1, 0, +1}` (`V=3`), per-seq 50/50 drift (`0.55 / 0.20 / 0.25`) | `c_t = \sum_{j \le t} \delta(x_j) ∈ \mathbb{R}` (`E[|c_T|] ≈ 9.6, 38.4, 76.8`) | 1-D MSE; metric = exact integer match `round(ŷ_T) == c_T` + MAE | `~0%` for bounded readouts at `T=256` |
| `s3_perm` | Task 4: Non-abelian `S_3` composition | `x_t ∈ {s=(0 1), r=(0 1 2)}` uniform (`V=2`) | `p_t = g(x_t) \circ p_{t-1} ∈ S_3` (`0..5`, starting at `e`) | 6-class CE | `16.7%` / `33.3%` (`S_3/A_3 \cong \mathbb{Z}/2\mathbb{Z}`) |

---

## 3. Matched-Parameter / Matched-State Recurrent Architectures (8 Models)

All 8 models share the exact same outer scaffold (`nn.Embedding(V, 16)` $\to$ recurrent core $\to$ `Linear(d_feat, d_mlp) -> GELU -> Linear(d_mlp, n_out)`), exact same optimizer, schedule, data order, and seeds (`101, 202, 303`). Total parameter counts are matched tightly to `~2,170–2,350` parameters (`±5%` across models per task), with exact parameter counts and state-scalar counts logged in the ledger.

1. **`A1_real_pos`** (`24` state scalars, `d_mlp=48`): Diagonal real linear RNN with strictly positive eigenvalues $r_t = \sigma(W_r e_t + b_r) \in (0, 1)^{24}$, $h_{t+1} = r_t \odot h_t + (W_u e_t + b_u)$, learnable $h_0$ (`b_r` initialized `+2.0`). Mamba/S4 positive-decay baseline.
2. **`A2_real_signed`** (`24` state scalars, `d_mlp=48`): Identical to `A1_real_pos` except signed eigenvalues $r_t = \tanh(W_r e_t + b_r) \in (-1, 1)^{24}$ (Grazzi et al. 2024 negative-eigenvalue control). Exact same parameter and state count as `A1_real_pos`.
3. **`B_wrapped_eqbit`** (`24` state scalars = `12` unitary wrapped complex oscillators, `d_mlp=72`): **Mandatory isomorphism control.** Pure unitary wrapped complex recurrence $z_{t+1} = \mathrm{normalize}(e^{i(\omega + W_\phi e_t)} \odot z_t) \in (S^1)^{12}$ (zero exponential decay, freely learned frequencies, single-harmonic wrapped readout `[\mathrm{Re}\,z_t, \mathrm{Im}\,z_t] ∈ \mathbb{R}^{24}`).
4. **`C_sheet_2`** (`12` phase state scalars, `d_mlp=38`): `Sheet`-native 2-sheet spinor phase accumulator $\theta_{t+1} = \theta_t + \omega + W_\theta e_t \in \mathbb{R}^{12}$ with dual-harmonic spinor readout `[\cos\theta_t, \sin\theta_t, \cos(\theta_t/2), \sin(\theta_t/2)] ∈ \mathbb{R}^{48}`.
5. **`D_sheet_N`** (`12` phase state scalars, `d_mlp=38`): `Sheet`-native multi-sheet cyclic phase accumulator $\theta_{t+1} = \theta_t + \omega + W_\theta e_t \in \mathbb{R}^{12}$ partitioned into 3 equal banks ($4$ channels each with $N \in \{2, 3, 8\}$) and dual-harmonic cyclic readout `[\cos\theta_t, \sin\theta_t, \cos(\theta_t/N_j), \sin(\theta_t/N_j)] ∈ \mathbb{R}^{48}`.
6. **`E_unwrapped_eml`** (`24` state scalars = `12` phase + `12` unwrapped height, `d_mlp=44`): Unwrapped `Sheet` accumulator $\theta_{t+1} = \theta_t + \omega + W_\theta e_t$, $h_{t+1} = h_t + b_h + W_h e_t$ retaining unbounded height $h_t$ alongside wrapped phase `[\cos\theta_t, \sin\theta_t, h_t] ∈ \mathbb{R}^{36}`.
7. **`F_su2_spinor`** (`24` state scalars = `6` unit quaternions in $\mathrm{Spin}(3) \cong \mathrm{SU}(2)$, `d_mlp=28`): Non-abelian unit-quaternion recurrence $q_{t+1} = \mathrm{normalize}(u(e_t) \otimes q_t)$ with exact Hamilton product and dual spinor + $\mathrm{Spin}(3)\to\mathrm{SO}(3)$ 2:1 quadratic readout `[q_t, R_6(q_t)] ∈ \mathbb{R}^{60}` (direct 3D analogue of `C_sheet_2`'s dual `(S, S^2)` readout).
8. **`G_gru`** (`16` state scalars, `d_mlp=28`): Standard PyTorch `nn.GRU(16, 16)` nonlinear baseline with learnable $h_0$ at matched parameter count.

---

## 4. Training Hyperparameters (Locked)

- Seeds: `[101, 202, 303]` (paired per-seed RNG for both model initialization and training batches; fixed disjoint eval sets across seeds).
- `T_train = 32`, `T_eval = [32, 128, 256]`, `N_eval = 1,024` sequences per length.
- `steps = 1,000`, `batch_size = 128` (`128,000` sequences = `4,096,000` token transitions per run).
- Optimizer: `AdamW(lr=6e-3, weight_decay=0.0)` with `50`-step linear warmup and cosine decay to `1e-4`; gradient norm clip `1.0`.
- Exact parallel associative scans used for `A1`, `A2`, `F_su2_spinor` (and `cumsum` for `B`, `C`, `D`, `E`); exact numerical equivalence to step-by-step sequential recurrence verified in unit tests (`max_abs_err < 1e-5`).

---

## 5. Pre-Registered Decision Criteria (PASS / FAIL / NULL)

1. **Gate G1 — 2D Abelian Sheet Covers (`C_sheet_2`, `D_sheet_N`) on Modular Tasks at `T=256`:**
   - **G1a (vs Real Baselines):** `C_sheet_2` / `D_sheet_N` beat `A1_real_pos` and `A2_real_signed` by `≥ +5.0 pp` on `3/3` seeds at `T=256` on modular counting (`mod8`, `mod3`, and vs `A1_real_pos` on `parity_mod2`).
   - **G1b (vs Mandatory Equal-Bit Isomorphism Control `B_wrapped_eqbit`):** `C_sheet_2` or `D_sheet_N` beats `B_wrapped_eqbit` by **`≥ +5.0 pp` on `3/3` seeds at `T=256`** on `parity_mod2`, `mod8`, or `mod3`. If `G1b` fails, report plainly that 2D abelian sheet covers are empirically isomorphic to equal-width unitary wrapped complex oscillators on finite modular state tracking.
2. **Gate G2 — Unwrapped Staircase Height (`E_unwrapped_eml`) on `unbounded_count` at `T=128/256`:**
   - `E_unwrapped_eml` achieves `≥ 90.0%` exact integer accuracy at BOTH `T=128` and `T=256` (`3/3` seeds) AND beats ALL wrapped/bounded models (`B_wrapped_eqbit`, `C_sheet_2`, `D_sheet_N`, `F_su2_spinor`, `G_gru`) by **`≥ +50.0 pp` on `3/3` seeds at `T=256`**. Head-to-head comparison against `A1_real_pos` and `A2_real_signed` is also reported explicitly.
3. **Gate G3 — Non-Abelian `SU(2)` Spinor (`F_su2_spinor`) on `s3_perm` at `T=256`:**
   - `F_su2_spinor` beats **ALL 6 abelian models** (`A1_real_pos`, `A2_real_signed`, `B_wrapped_eqbit`, `C_sheet_2`, `D_sheet_N`, `E_unwrapped_eml`) by **`≥ +15.0 pp` on `3/3` paired seeds at `T=256`** and exceeds the `33.33%` abelianization ceiling (`S_3/A_3 \cong \mathbb{Z}/2\mathbb{Z}`). Head-to-head comparison against nonlinear `G_gru` is reported plainly.

No post-hoc task changes, seed cherry-picking, or threshold adjustments are permitted after training starts. Negative and null results will be reported verbatim.
