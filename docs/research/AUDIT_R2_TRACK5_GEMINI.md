# Round 2 Adversarial Audit — Track 5 (Wave & Bilinear Kill-Tests)

- **Date:** 28 December 2026
- **Auditor:** Gemini (Cross-Family Cold Audit of Codex Track 5 Build)
- **Overall Verdict:** **`SCOPE_NARROWED`**
  - **Part A · Direction 2 (`STOP_WAVE_DIRECTION2`):** **`CONFIRMED`**
  - **Part A · Direction 3 (`PASS_D3` → `CONDITIONAL_SOFTWARE_ONLY`):** **`SCOPE_NARROWED`**
  - **Part B · `eml-fast-bilinear` Gate 1 & Gate 2 (`PARK_REFERENCE_LIBRARY`):** **`CONFIRMED`** (schema tightened to expose `SUBOPTIMAL_COMMUTATIVE`)
- **Machine-Readable Ledger:** [AUDIT_R2_TRACK5_GEMINI.json](AUDIT_R2_TRACK5_GEMINI.json)
- **Audited Artifacts:** [WAVE_AND_BILINEAR_KILLTEST.md](WAVE_AND_BILINEAR_KILLTEST.md) · [WAVE_AND_BILINEAR_KILLTEST.json](WAVE_AND_BILINEAR_KILLTEST.json) · [run.py](../../experiments/wave_killtest/run.py) · [account.py](../../experiments/wave_killtest/account.py) · [pack.py](../../experiments/wave_killtest/pack.py) · [probe.py](../../experiments/wave_killtest/probe.py) · [ledger.py](../../experiments/wave_killtest/ledger.py) · [audit.py](../../experiments/fast_bilinear_gate/audit.py) · [overflow.py](../../experiments/fast_bilinear_gate/overflow.py) · [bench.c](../../experiments/fast_bilinear_gate/bench.c) · [profile_gate.py](../../experiments/fast_bilinear_gate/profile_gate.py) · [main.rs](../../experiments/fast_bilinear_gate/src/main.rs) · [test_wave_and_bilinear_killtest.py](../../tests/test_wave_and_bilinear_killtest.py)

---

## Executive Summary

Codex's Track 5 execution is **numerically clean, leak-free, and reproducible**: re-running `ledger.collect()` cold reproduced [WAVE_AND_BILINEAR_KILLTEST.json](WAVE_AND_BILINEAR_KILLTEST.json) with **0 diffs**, all **60 arm-seed checkpoints** (`20` arms × `3` seeds `101, 202, 303`) are finite (`0` NaN/Inf) with exact byte counts and SHA-256 parity against `payloads.json`, and every headline number in [WAVE_AND_BILINEAR_KILLTEST.md](WAVE_AND_BILINEAR_KILLTEST.md) matches the underlying raw artifacts. Both stop/park decisions (**`STOP_WAVE_DIRECTION2`** and **`PARK_REFERENCE_LIBRARY`**) are strongly confirmed by independent executable witnesses.

However, the headline **`PASS_D3`** for Wave Direction 3 (`W4`, `Hybrid`) was **overstated in three concrete ways** and has been narrowed to **`CONDITIONAL_SOFTWARE_ONLY`** (matching the pre-registered category in [WAVE_DIRECTION.md §6](WAVE_DIRECTION.md#L198-L199)):

1. **Positive-only `Real` baseline confound (`SignedReal` witness):** Restricting `Real`/`Real4`/`RealHybrid` to strictly positive eigenvalues $r = \exp(-\exp(\nu)) \in (0, 1)$ inflated complex phase's apparent NLL win by **2–10×**. Allowing alternating signed real eigenvalues $\pm r \in (-1, 1)$ (`0` extra params, `0` extra bytes, `0` extra FLOPs, `0` complex phase) closed **`90.2%`** of `W3`'s gap (`1.8317 → 1.6928` vs `1.6778`), **`74.6%`** of `W4`'s gap (`1.7284 → 1.6080` vs `1.5670`), and **`49.8%`** of `Hybrid`'s gap (`1.7031 → 1.6415` vs `1.5795`) on seed 101. Continuous phase retains a smaller, real NLL residual (`-0.015` to `-0.062` nats on seed 101), not the headline `-0.090` to `-0.129` nats.
2. **`Hybrid` lost to `RealHybrid` on scope reversal (`-8.98 pp`), and `Real` controls already beat `B0`:** In the 2:1 `Hybrid`, complex phase *hurt* direct scope reversal (`78.39%` = `602/768` vs `RealHybrid` `87.37%` = `671/768`, losing 2/3 seeds) and trailed on multi-hop (`1/1,536` vs `5/1,536`). Both `Real4` (`90.23%`, `1.7734` NLL) and `RealHybrid` (`87.37%`, `1.7727` NLL) already clear every `B0`-relative `competitive` bar without complex phase.
3. **Cartesian software simulation only (`sheet_conversions = 0`):** [WAVE_DIRECTION.md §6](WAVE_DIRECTION.md#L198-L199) reserves `CONDITIONAL` (software-only hybrid, no custom wave silicon) for Cartesian-only passes where polar `Sheet` hardware is neither tested nor justified.

Additionally, one minor code bug was fixed in [run.py](../../experiments/wave_killtest/run.py#L229-L236) (`deploy()` omitted the BF16 `round_input` pre-hook on `FrozenProjection` / `FullSinh`), [audit.py](../../experiments/fast_bilinear_gate/audit.py) was extended to expose `SUBOPTIMAL_COMMUTATIVE` per [KILLTEST_PLAN.md](../../EML-based%20Products/eml-fast-bilinear/KILLTEST_PLAN.md#L18), and 3 new adversarial regression test methods (12 total tests) were added to [test_wave_and_bilinear_killtest.py](../../tests/test_wave_and_bilinear_killtest.py).

---

## 1. End-to-End Verification & Accounting Audit

| Check | Witness / Method | Result |
|---|---|---|
| Existing unit tests | `.venv/bin/python -B -m unittest -v tests.test_wave_and_bilinear_killtest` | **9/9 PASS** pre-edit; **12/12 PASS** post-edit |
| Ledger reproducibility | Cold `ledger.collect()` diff against saved JSON | **0 diffs** across all keys |
| Checkpoint integrity & byte parity | Loaded all 60 `.pt` files (`20` arms × `3` seeds), checked `torch.isfinite`, ran `pack()`, checked SHA-256 & byte lengths against `payloads.json` and `account()` | **60/60 finite, exact byte count & exact SHA-256** |
| Corpus pinning & data leakage | Verified `b3_corpus_ctx128.npz` SHA-256 + 3 split hashes; pilot uses `tr[:1024]` & `val[:256]`; test evaluated once on untouched `test` (`5,274` frames); scope eval uses disjoint `"case / \| / find"` templates | **Zero leakage confirmed** |
| Report table parity | Programmatically cross-checked all 20 rows of Table 1, 12 rows of Table 2, 7 rows of D3 Table, 13 rows of Gate 1 Table, 13 rows of C99 Table, and 10 rows of Prover Table | **100% exact match to reported precision** |
| `deploy()` BF16 input hook audit | Checked `_forward_pre_hooks` on all arms | **Minor bug found & fixed:** `B2` (`FrozenProjection`) and `Native` (`FullSinh`) had `0` pre-hooks (64-frame NLL delta `+0.000078` on `B2`, `+0.000014` on `Native`; zero verdict impact) |

---

## 2. Adversarial Attack — Part A (Wave Direction 2 & 3)

### 2.1 Direction 2 (`STOP_WAVE_DIRECTION2` — CONFIRMED)

- Exact deployed-byte parity verified at **`86,240` bytes** across `B1` (`41,760` packed INT4 weights + `11,392` FP32 scales + `33,088` BF16 emb/bias), `W2`, `W1`, `Byte`, `Small`, `Small32`, `Group`, and `DCT`.
- Exact steady-state MAC/FLOP parity verified between `W2` and `Flop` (`50,280` projection MACs; `81,000` total MACs and `168,428` arithmetic FLOPs at `T=128`), while `W2` incurs an uncharged carrier-generation overhead of `12,000` angle multiplies, `24,000` sin/cos calls, and `24,000` norm multiplies (or `+96,000` B FP32 carrier scratch).
- `W2`'s frequencies genuinely moved during training (max `|Δfreq| = 0.040–0.123` across the 13 layers on seed 101), yet `W2` (`2.42459`) still trailed fixed-grid `W1` (`2.2869`), equal-byte `Byte` (`2.42365`, 1/3 wins), equal-FLOP `Flop` (`2.32788`, 0/3), `Small` (`2.1480`, 0/3), `Small32` (`2.3699`, 0/3), and equal-byte `B1` INT4 (`1.96816`, `+0.45643` nats vs `+0.030` stop gate). **`STOP_WAVE_DIRECTION2` is airtight.**

### 2.2 Direction 3 (`PASS_D3` → `CONDITIONAL_SOFTWARE_ONLY` — SCOPE_NARROWED)

#### Witness 1: Strictly-Positive `Real` Baseline Confound (`SignedReal`, Seed 101, `lr = 0.006`)

In [run.py](../../experiments/wave_killtest/run.py#L125-L137), `Real`/`Real4`/`RealHybrid` enforce $r_k = \exp(-\exp(\nu_k)) \in (0, 1)$, restricting the real-diagonal baseline to strictly positive low-pass EMAs. A real diagonal recurrence $z_k(t+1) = s_k r_k z_k(t) + u_k(t)$ with alternating fixed signs $s_k \in \{+1, -1\}$ (`SignedReal`) requires **0 extra parameters**, **0 extra deployed bytes**, **0 extra FLOPs**, and **0 complex arithmetic**, yet enables negative real eigenvalues (alternating-sign / high-pass filters).

| Topology (Seed 101, `lr=0.006`, `100,064` params, `200,128` B) | Positive-Only `Real*` | **`SignedReal*` ($\pm r$)** | Complex `W*`/`Hybrid` | Claimed Complex Gain | **Residual Complex Gain vs `SignedReal*`** | Share Explained by Sign Alone |
|---|---:|---:|---:|---:|---:|---:|
| Pure 2-layer recurrence (`Real` / `SignedReal` / `W3`) | 1.8317 | **1.6928** | 1.6778 | -0.1540 | **-0.0150** | **90.2%** |
| 1-rec + 1-attn (`Real4` / `SignedReal4` / `W4`) | 1.7284 | **1.6080** | 1.5670 | -0.1614 | **-0.0410** | **74.6%** |
| 2-rec + 1-attn (`RealHybrid` / `SignedRealHybrid` / `Hybrid`) | 1.7031 | **1.6415** | 1.5795 | -0.1236 | **-0.0620** | **49.8%** |

**Interpretation:** Complex phase still provides a **genuine, non-zero** NLL advantage (`-0.015` to `-0.062` nats on seed 101), so Direction 3 is *not* falsified — but **50% to 90% of the headline NLL gap came from depriving the real baseline of negative eigenvalues**, not from continuous phase rotation. Any future `1M`-scale follow-up MUST benchmark against `SignedReal` ($\pm r \in (-1, 1)$).

#### Witness 2: `Hybrid` vs `RealHybrid` Direct Scope Reversal & Multi-Hop Collapse

| Arm | Direct Scope (`128_1` / `512_1`, `768` pairs) | Multi-Hop (`2` & `3` hops, `1,536` pairs) | Beats `Real` Control on Scope? | `Real` Control Already Clears `B0` Gate? |
|---|---:|---:|---|---|
| `B0` (`-log1p(lag)` attn) | `72.79%` (`559/768`) | `0.85%` (`13/1,536`) | — | — |
| `Real4` | `90.23%` (`693/768`) | `0.52%` (`8/1,536`) | — | **Yes** (`-0.173` nats, `49.9%` mem cut, `124%` of `B0` scope) |
| `W4` | `93.10%` (`715/768`) | `0.00%` (`0/1,536`) | Yes (`+2.86 pp`, 2/3 seeds) | — |
| `RealHybrid` | `87.37%` (`671/768`) | `0.33%` (`5/1,536`) | — | **Yes** (`-0.174` nats, `56.5%` mem cut, `120%` of `B0` scope) |
| `Hybrid` | `78.39%` (`602/768`) | `0.07%` (`1/1,536`) | **No (`-8.98 pp`, 1/3 seeds)** | — |

In `Hybrid`, complex phase **regressed direct scope reversal by `-8.98 pp`** relative to `RealHybrid`, and multi-hop chaining failed across every arm (`0–13 / 1,536`; single-prompt hits hover at `~50%`, confirming models guess one of the two candidate digits independent of `accept`/`ignore`). `Hybrid` only cleared the `competitive` scope threshold because [ledger.py](../../experiments/wave_killtest/ledger.py) compared it against the weak `-log1p(lag)` `B0` control (`72.79%`), not against `RealHybrid` (`87.37%`).

#### Witness 3: LR-Ceiling Check & `scan_max_logit_diff` Root-Cause

- **LR ceiling (`lr = 0.012`, seed 101):** Every arm hit the top of its 2-point LR grid (`0.006` / `0.003`) on 3/3 seeds. Testing `lr = 0.012` on seed 101 yielded worse test NLL across all three tested arms — `B0` (`2.0286` vs `1.8622`, `+0.1664`), `Real4` (`1.8301` vs `1.7284`, `+0.1017`), and `W4` (`1.6685` vs `1.5670`, `+0.1015`) — under constant LR, ruling out baseline LR starvation.
- **`scan_max_logit_diff` (`0.039–0.103`):** Comparing FFT `Memory.forward` vs sequential `probe.scan` in pure FP32 (without `deploy()` hooks) yields max logit diffs of only `1.34e-5` (`W3`), `9.54e-6` (`W4`), and `1.24e-5` (`Hybrid`). The `0.039–0.103` deployed logit diffs are confirmed BF16 boundary tie-breaks at `self.C`'s `round_input` hook (`64`-frame NLL difference `2e-6..1e-5`).

---

## 3. Adversarial Attack — Part B (`eml-fast-bilinear` Gate 1 & Gate 2)

### 3.1 Gate 1 — Literature Novelty & BN254 Field Suboptimality (`CONFIRMED`, schema tightened)

- Cross-checked all 13 kernels across [BilinearKernels.lean](../../lean/EML/BilinearKernels.lean), [fast_bilinear_kernels.h](../../EML-based%20Products/eml-fast-bilinear/c99/fast_bilinear_kernels.h), [eml_fast_bilinear.rs](../../EML-based%20Products/eml-fast-bilinear/zk/arkworks/eml_fast_bilinear.rs), and [zk_r1cs_report.json](../../EML-based%20Products/eml-fast-bilinear/zk_r1cs_report.json): exact `335 → 197` product match, **0 genuinely novel ranks**.
- **Classical comparisons verified:** `cl20_7mult` (Strassen 7 via $Cl(2,0) \cong M_2(\mathbb{R})$), `sym2_matmul_6mult` (2×3 sym mat-vec, divisor 1 beats catalog divisor 2), `so3_cross_5mult` (3×3 alternating determinant tensor rank 5), `winograd_f23_4mult` / `f33_5mult` (textbook $m+r-1$), `rect232_matmul_11mult` (Hopcroft–Kerr 1971 exact 11), `sym3_matmul_18mult` (3×6 sym mat-vec), `cl30_21mult` & `cmat2_21mult` (Strassen 7 × Gauss 3 = 21), `dual_quat_24mult` (3 × Howell–Lafon 8 = 24), `quat_8mult` (Howell–Lafon 1975 exact 8 over $\mathbb{R}$), `sym4_matmul_44mult` (beaten by 4×10 = 40 sym mat-vec → `LEAN_FORMALIZATION_VALUE_ONLY`), and `mat333_23mult` (Laderman 1976 23 non-commutative; **beaten by Makarov 1986 22 and Rosowski 2019 21 in the commutative ring / R1CS model**).
- **Schema fix applied:** [KILLTEST_PLAN.md](../../EML-based%20Products/eml-fast-bilinear/KILLTEST_PLAN.md#L18) required flagging commutative suboptimality. [audit.py](../../experiments/fast_bilinear_gate/audit.py) now explicitly reports `commutative_upper` (`21` for `mat333_23mult`, `40` for `sym4_matmul_44mult`) and `commutative_classification: "SUBOPTIMAL_COMMUTATIVE"` alongside the separated bilinear `classification`.
- **BN254 field witness verified:** Since $p_{\text{BN254}} \equiv 1 \pmod 4$, $\exists s \in \mathbb{F}_p$ with $s^2 = -1$. Verified on 50 random trials in Python that $\mathbb{H}_{\mathbb{F}_p} \cong M_2(\mathbb{F}_p)$ evaluates quaternion multiplication in **7** BN254 multiplications (beating `quat_8mult`'s 8) and splits `cmat2` / `cl30` into two $M_2(\mathbb{F}_p)$ products taking **14** multiplications (beating `21`).

### 3.2 Signed-Overflow UBSan Witness (`CONFIRMED`)

- Independently compiled `3954548^:EML-based Products/eml-fast-bilinear/c99/fast_bilinear_kernels.h` with `gcc -std=c99 -O2 -fsanitize=undefined -fno-sanitize-recover=undefined`: running `cl20_7mult` on `a0 = b0 = INT32_MIN` exited with code **1** and stderr:
  `runtime error: signed integer overflow: 4611686018427387904 * 4 cannot be represented in type 'long long int'`.
- Independently stress-tested **all 13 kernels** in the working `__int128` header on `INT32_MIN`, `INT32_MAX`, `±1`, and alternating `INT32_MIN`/`INT32_MAX` patterns under `gcc -std=c99 -O3 -Wall -Wextra -Werror -fsanitize=undefined -fno-sanitize-recover=undefined`: exit code **0**, bit-exact match with `_ref` on every kernel.
- *Provenance note:* `experiments/fast_bilinear_gate/ubsan.log` captures the pytest run (`2 passed in 30.57s`), while the actual UBSan stderr witness is stored in [overflow.json](../../experiments/fast_bilinear_gate/overflow.json).

### 3.3 Gate 2 — C99 & BN254 Prover Benchmarks (`CONFIRMED`)

- **C99 (`bench.c`):** Independent re-compilation at both `-O2 -march=native` and `-O3 -march=native` plus assembly inspection (`234` `imul` instructions emitted, zero DCE) confirms the `__int128` fast kernels are genuinely **2–5× slower** than `_ref` on x86-64 (`quat_8mult`: `12.8 ns` ref vs `88 ns` fast; `mat333_23mult`: `24.8 ns` vs `143 ns`; `sym4_matmul_44mult`: `83 ns` vs `371 ns` at `-O3`).
- **BN254 Groth16 prover (`main.rs` / `profile_gate.py`):**
  - Independently re-ran `RAYON_NUM_THREADS=1 experiments/fast_bilinear_gate/target/release/profile-gate`: reproduced exact `4,736` vs `4,480` constraints, verified all proofs live, and observed noisy parity / slight overhead matching `trace.log`.
  - Constraint math verified: `32 × 8 × 16 = 4,096` bit range-check constraints + `128` public output equality constraints + `512` (ref) vs `256` (fast) quaternion constraints $\implies f = 512/4,736 = 10.81\%$, Amdahl ceiling $= 4,736/4,480 = \mathbf{1.0571\times}$ (`< 1.10×` kill bar).
  - Measured `trace.log` speedups: `1.0384×` ratio of medians (`1.0337×` median of 8 paired ratios, range `0.8852–1.1351×`, **3/8 pairs slower** for `fast`), `1.0180×` preflight + proof.
  - **Structural Groth16 root cause verified:** With `129` instance variables (`1` constant + `128` public outputs), both `4,736 + 129 = 4,865` and `4,480 + 129 = 4,609` round up to the **exact same `2^13 = 8,192` QAP FFT domain**, while `quat_8mult`'s denser linear combinations slow witness generation (`+12.5%`), constraint synthesis (`+16.7%`), and LC inlining (`+31.9%`). **`PARK_REFERENCE_LIBRARY` is airtight.**

---

## 4. Fixes & Regression Tests Applied

1. **[run.py](../../experiments/wave_killtest/run.py#L229-L236):** Extended `deploy()` to register `round_input` on `FrozenProjection` (`B2`) and `FullSinh` (`Native`).
2. **[ledger.py](../../experiments/wave_killtest/ledger.py#L106-L157) & [WAVE_AND_BILINEAR_KILLTEST.json](WAVE_AND_BILINEAR_KILLTEST.json):** Narrowed Cartesian-only D3 passes (`sheet_conversions == 0`) to `CONDITIONAL_SOFTWARE_ONLY` per [WAVE_DIRECTION.md §6](WAVE_DIRECTION.md#L198-L199), and surfaced `scope_vs_real`, `beats_real_scope`, `real_control_competitive`, `sheet_conversions`, and `positive_only_real_control` in `gates["D3_checks"]`.
3. **[audit.py](../../experiments/fast_bilinear_gate/audit.py#L9-L66):** Added `commutative_upper` and `commutative_classification` (`SUBOPTIMAL_COMMUTATIVE` for `mat333_23mult` and `sym4_matmul_44mult`).
4. **[WAVE_AND_BILINEAR_KILLTEST.md](WAVE_AND_BILINEAR_KILLTEST.md):** Narrowed headline D3 verdict from `PASS_D3` to `CONDITIONAL_SOFTWARE_ONLY` with explicit `SignedReal`, `Hybrid`-vs-`RealHybrid`, and `SUBOPTIMAL_COMMUTATIVE` caveats.
5. **[test_wave_and_bilinear_killtest.py](../../tests/test_wave_and_bilinear_killtest.py):** Added adversarial regression tests for `CONDITIONAL_SOFTWARE_ONLY` & `RealHybrid` scope dominance, native `deploy()` BF16 hooks, `SUBOPTIMAL_COMMUTATIVE` & BN254 7-mult quaternion isomorphism, and Groth16 `8,192` QAP FFT domain parity & paired ratios (`12/12` PASS).
