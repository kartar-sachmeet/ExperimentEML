# `eml-certify` Pre-Registered Real-Kernel Audit Protocol (v2.3 — Commit A2 Pre-Mining Amendment)

**Status:** COMMIT A2 AMENDED (PRE-MINING) — All GPT & Claude A1 code-review blockers fixed and logged in [`DEVIATIONS.md`](DEVIATIONS.md); Pool B1 remains **NARROW** (`20/13` strict primary + conditional secondary); zero diffs read, zero mined cases touched, zero scored runs executed.
**Scope Cut:** Lean 4 `MonotoneIntervals`, DO-178C certification, and Triton/LLVM AST compiler pitches are **excluded**. This protocol tests `eml-certify` strictly as an **automated elementwise numerics CI gate** (`bf16` / `fp16` / fixed-scale `fp8` RNE exhaustive + 256→2048-bit Arb single-rounded continuum verification).
**Companion Files (All Locked in Commit A0):**
- Deviations log (created empty at Commit A0): [`DEVIATIONS.md`](DEVIATIONS.md)
- Count-only dry-run script & aggregate counts: [`mining_dryrun.py`](mining_dryrun.py), [`mining_dryrun_counts.json`](mining_dryrun_counts.json)
- Frozen mining specification & script: [`mining.py`](mining.py)
- Frozen verdict engine & Rule 1–7 unit tests: [`score_audit.py`](score_audit.py), [`test_score_audit.py`](test_score_audit.py)
- 20 frozen random seeds for Baseline 1b: [`seeds.json`](seeds.json)
- OpenTimestamps proof of Commit A0 SHA: `COMMIT_A0_SHA.txt.ots` (stamped immediately after Commit A0)

---

## 0. Count-Only Dry Run Results & Pre-Registered Prediction (Recorded Prior to Commit A0)

Executed [`mining_dryrun.py`](mining_dryrun.py) over `2023-01-01` to `2026-12-07` (`180`-day control cutoff `2026-06-11`), inspecting **only** commit subject lines via `gh api` (zero diffs read, zero SHAs/messages printed, zero disk clones):

| Pool | Unique Commits | Bug Candidates (`>=15` bar) | Accepted Controls `>=180d` (`>=8` bar) | Buildable w/o C++ Source Build? | Clears 15/8? |
| :--- | :---: | :---: | :---: | :--- | :---: |
| **Pool B1-STRICT (LOCKED) — Pure-Triton Strictly-Elementwise** (`Liger-Kernel` `geglu/swiglu/relu_squared/dyt` + `Unsloth` `geglu/swiglu` ONLY) | **81** | **20** | **13** | **YES** (100% pure Python/Triton) | **PASS (`20>=15`, `13>=8`)** |
| *Pool B1-RAW (Informational — includes `vLLM`/`SGLang` Python wrappers + `Unsloth` `fp8.py`)* | *301* | *35* | *80* | *Wrappers call C++/CUDA unless tested via `forward_native`; `fp8.py` likely includes dynamic/block reductions* | *PASS (`35/80` raw; narrowed to `20/13` strict)* |
| **Pool A1 — Mode 2 PyTorch CPU ATen C++** (`Activation.cpp`, `Gelu.h`, `UnaryOpsKernel.cpp`, `PowKernel.cpp`) | 80 | 20 | 14 | **NO** (clears count bar at `20/14`, but ruled out by the `20 GB` local disk limit preventing C++ source builds; multi-month release wheels conflate unrelated commits) | **BLOCKED BY DISK** |
| **Pool A2 — Mode 2 PyTorch Pure-Python Inductor** (`decomposition.py`, `lowering.py` — hit 300-commit page cap per path) | 589 | 3 | 2 | YES | **FAIL** |
| **Pool B2 — vLLM CUDA C++** (`activation_kernels.cu`, `fp8/common.cu`, informational) | 45 | 3 | 27 | Prebuilt wheels only | **FAIL** |

- **Locked Mode & Narrowed Pool Decision:** **Mode 1 (RTX 4090 pod)** is locked at Commit A0 using the **narrowed Pool B1-STRICT (`20` bug candidates / `13` controls)** as primary pool:
  1. **Primary Pool (Pure-Triton Strictly Elementwise):** `linkedin/Liger-Kernel` (`src/liger_kernel/ops/{geglu,swiglu,relu_squared,dyt}.py`) + `unslothai/unsloth` (`unsloth/kernels/{geglu,swiglu}.py`) = **`20` bug candidates / `13` controls** (`35/80` raw before excluding wrappers & `fp8.py`).
  2. **Conditional Secondary Admissions (Strict Up-Front Rules):**
     - `vllm-project/vllm` (`vllm/model_executor/layers/activation.py`) and `sgl-project/sglang` (`python/sglang/srt/layers/activation.py`) are admitted **ONLY** if the pair is explicitly tested through its pure-PyTorch `forward_native` fallback path (stated up front in the contract) — NOT via C++/CUDA `torch.ops._C` / `sgl_kernel`.
     - `unslothai/unsloth` (`unsloth/kernels/fp8.py`) is admitted **ONLY** on a strictly elementwise **fixed-scale** cast path (any dynamic/block-scaling reduction path is ineligible).
  3. **Acknowledged Attrition Risk:** Because the `20` primary bug candidates come from subject-line regex matches, some commits may turn out non-numerical, non-elementwise, or non-kernel-modifying after the Curator inspects diffs. Coming up short (`< 10` eligible bug pairs or `< 5` accepted-change controls) is an explicitly valid, honored outcome under **Rule 2 (`INSUFFICIENT_EVIDENCE`)** — the bar will NOT be lowered.
- **Pre-Registered Prediction (Written Before Commit A0):** We explicitly predict that on `bf16`/`fp16`/`fp8` ML kernels at upstream tolerances, **`eml-certify` (256-bit Arb single-rounded) will TIE Baseline 2a (identical adapter with `torch.float64` double-rounded reference)** — ending in **Rule 4 or Rule 5** — because `float64` has 42–50 guard bits above `bf16`/`fp16`/`fp8`. Testing whether Arb provides *any* edge over `float64` on ML kernels is a primary goal of this audit.

---

## 1. Three-Stage Lock Architecture (A0 $\to$ A1 $\to$ B) & Blinding

All protocol commits are published off-machine to a **dedicated new private repository (`sachmeetsb/eml-certify-prereg`)** — NEVER pushed to the public `origin/main` repo (which holds 15 unrelated unpushed commits).

### Stage Locks
1. **Commit A0 — Rules & Mining Lock (BEFORE Adapter Dev or Mining):**
   Locks into `eml-certify-prereg`:
   - This `AUDIT_PROTOCOL_FROZEN.md` (v2.1) and empty `DEVIATIONS.md`,
   - `mining_dryrun.py` + `mining_dryrun_counts.json`,
   - Exact mining script `mining.py` (frozen repos, file paths, date window `2023-01-01..2026-12-07`, regexes, and deterministic selection order),
   - Frozen `score_audit.py` + synthetic unit test suite proving every verdict (Rules 1–7) triggers cleanly,
   - The 20 frozen random seeds for Baseline 1b.
2. **Commit A1 — Compiled-Kernel Adapter & Baselines Lock (BEFORE ANY Mining):**
   Locks into `eml-certify-prereg`:
   - Real compiled-kernel adapter wrapping `eml-certify`'s Arb core: runs compiled GPU/Triton/PyTorch kernels, captures raw input/output bits, supports `bf16`, `fp16`, and fixed-scale `fp8` (`E4M3FN`/`E5M2` round-to-nearest-even), 256→512→1024→2048-bit Arb precision escalation, B1–B3, B4 analytical `sympy.diff` backward check on fixed `grad_out`, and B5 parity checks,
   - Baseline 1 harness (`upstream_tests` + `random_20seed`),
   - Baseline 2a (`equal_scope_float64`: **identical adapter** swapping ONLY the Arb oracle for `torch.float64` cast to target dtype) AND Baseline 2b (`independent_mpfr`: independent MPFR reference checker on the same recorded raw bits).
   - **Development & Plumbing Pilot Constraint:** Built and tested **exclusively** on a fixed disjoint development set (**`tanh`, `sigmoid`, `elu`, `selu`, `hardswish`, `erfc`, `logit`**) plus synthetic planted bugs (including the 1+1 synthetic plumbing pilot). **ZERO** Phase 1 kernels and **ZERO** mined commits are inspected or executed before Commit B.
3. **Commit B — Sealed Case Manifest & Environment Lock (BEFORE Scoring):**
   Locks into `eml-certify-prereg`:
   - Independent Curator's blinded `10 + 5` Phase 0 manifest (opaque pair IDs + wrapper SHA-256 hashes, NO labels),
   - Exact pinned upstream SHAs / package versions, confirmed dispatch paths, and full per-kernel contract table for all 12 Phase 1 kernels,
   - Exact `uv pip freeze` + GPU model + CUDA/Triton driver versions.

### Role Separation & Cryptographic Blinding
- **Role A — Independent Curator (Separate Session & Directory on Pod):** Runs frozen `mining.py`, verifies eligibility (bounded 180-day control check + D7 no bug fix in same file in following 180 days), smoke-tests only, copies wrappers to strictly opaque `pair_XX_A.py` / `pair_XX_B.py` filenames, randomizes A/B order, encrypts the ground-truth label key with **`gpg --batch --yes --pinentry-mode loopback -c`**, and **deletes the Curator directory completely before Role B starts**.
- **Role B — Scorer:** Runs sequentially after Role A exits. Never opens `candidates.csv`, git logs, or diffs. Runs Commit A2 tools strictly on opaque sealed wrappers + frozen formula table and executes `score_audit.py`. A **`CRASH`** after Commit B is final.
- **Warm CI Definition (D5):** `"warm CI <= 60s/kernel/dtype"` is explicitly defined with the Arb reference table pre-cached on disk (`cache_dir`).
- **Voiding Rule (Strict):** Changing `score_audit.py`, eligibility rules, contracts, or `eml-certify`/adapter code after mining begins **VOIDS the run** (or any Arb vs MPFR 4.2.2 oracle disagreement voids affected findings under Rule 1). Logging a post-mining change in `DEVIATIONS.md` documents the voiding; it does **not** make a voided run valid.

---

## 2. Hardware Environment (Locked at Commit A0)

- **Mode 1 (Locked):** Single rented **NVIDIA RTX 4090** pod with **150–200 GB** container disk, capped at **`<= 10` GPU-hours** (`<= $30` hard cap). **MUST be TERMINATED (never merely stopped) immediately on completion** so container storage does not continue billing.
- **Eligible Pairs (Zero Source Builds):** Pairs must be pure Python / Triton at both commits (`Liger-Kernel`, `Unsloth`, Python/Triton `vLLM`/`SGLang` layers) OR installable via prebuilt wheels on both sides. **No C++ or CUDA source builds.**
- *Excluded from Scored Gate:* Full `2^32` binary pair sweeps and `> 2^31`-element index tests (require larger VRAM than RTX 4090 / outside scored CI budget).

---

## 3. Baselines & CI Budget

Warm CI speed budget: **`<= 60` seconds per kernel per dtype**.

1. **Baseline 1 — Maintainer Status Quo:**
   - **Primary (1a):** The upstream project's **own pre-fix unit test suite** for that kernel (`MISSED`, `CAUGHT`, `NOT_RUN`, or `CRASH` — missing upstream test is recorded as `NOT_RUN`, NEVER as a miss!).
   - **Comparator (1b, separately labeled):** `torch.testing.assert_close` with the bad commit's contract `rtol`/`atol` on `10,000` draws from **`randn(σ = 1.0)`** across **20 frozen seeds** (`seeds.json`). Counts as detected iff **`>= 10 / 20` seeds** flag `(bad=FAIL, good=PASS)`.
   - **Definition of `"Missed by Baseline 1"`:** `b1_upstream_status == "MISSED"` AND `random_20seed` misses (`< 10 / 20` seeds).
2. **Baseline 2 — Dual Comparators (A2 Role Split — D4):**
   - **Baseline 2a (`equal_scope_float64` — Primary Comparator for Rules 5–6):** Exact same Commit A2 adapter (with native `torch.log1p` / `torch.expm1`), replacing **only** the Arb oracle with `torch.float64` rounded to target dtype. **"Beats Baseline 2"** is judged strictly against **Baseline 2a**.
   - **Baseline 2b (`independent_mpfr` — Oracle Cross-Check Only):** Independent MPFR 4.2.2 checker on recorded forward + backward raw bits; if Arb and MPFR disagree on any resolved reference value, every finding depending on that point is **VOIDED** (Rule 1).

---

## 4. Reference Oracle, Contract Precedence & Bug Taxonomy (B1–B5)

### Single-Rounding Escalating-Precision Arb Oracle
1. **Exact Source Formula:** Each kernel is checked strictly against **its own documented formula**, preserving piecewise branches verbatim (e.g., `softplus(x; beta, threshold)`).
2. **Single Rounding + Boundary Escalation:** Compute exact value in `256`-bit Arb and round **once** (round-to-nearest-ties-to-even, gradual underflow) to `bf16`, `fp16`, `float8_e4m3fn`, or `float8_e5m2`. If the ball straddles a rounding midpoint or overflow boundary, escalate **`256 -> 512 -> 1024 -> 2048` bits**; if still straddling, emit **`UNRESOLVED`**.
3. **Tolerance Precedence (From Bad Commit's Own Tree):**
   `(1) Documented kernel tolerance` $\to$ `(2) OpInfo / kernel unit-test override` $\to$ `(3) torch.testing.assert_close dtype defaults`. Post-hoc thresholds are forbidden.

### Frozen Bug Taxonomy (B1–B5 — Amended D1/D2/D6)
| Code | Definition |
| :---: | :--- |
| **B1** | **Spurious Non-Finite (`|x| <= 65504`):** Output is `NaN` or `±Inf` on a finite in-contract input (`|x| <= 65504`) where the **correctly rounded target-dtype result is finite**. |
| **B2** | **Wrong Sign / Wrong Limit (`|x| <= 65504`, NEVER exempted above 20!):** Wrong sign on non-zero output (outside target rounding ball around `0`) or wrong asymptotic limit/branch (e.g., `-32` when exact is `+32` ALWAYS fails B2!). |
| **B3** | **Pre-Existing Contract Tolerance Violation (`|x| <= 20` default, or `b3_full_domain=True`):** Error exceeds the pre-existing tolerance determined by §4 precedence. |
| **B4** | **Forward / Backward Disagreement (`|x| <= 65504` non-finite, `|x| <= 20` tol):** Backward kernel disagrees with analytical `sympy.diff` of the **forward kernel's own formula** beyond contract tolerance on fixed `grad_out = {1.0, -1.0, 0.5, -2.0, 16384.0, min_subnormal}` (`da` only for two-input `act(a)*b`; `DyT` forward-only). `max(1, |grad_out|)` scaling applies ONLY when upstream contract defines `bwd_atol` per unit of gradient. |
| **B5** | **Cross-Backend / Layout Parity Failure:** Two supposedly equivalent paths disagree beyond documented tolerance. Clean strided-input rejection (`contiguous`/`stride` error) records **`B5_UNSUPPORTED`** (NOT a failure or crash). |

**Two-Input & FP8 Contracts (A2):** Two-input kernels (`GEGLU`/`SwiGLU` `act(a)*b`) sweep `a` with `b in {1.0, -1.0, 0.5}` using formulas from `FROZEN_CONTRACT_FORMULAS`. FP8 contracts freeze `input_dtype`, `output_dtype`, and `fp8_overflow_mode in {"ieee_nan", "saturate"}` separately.

**Non-Bugs:** Intended approximation error, errors within contract tolerance, documented FTZ, `-0.0` vs `+0.0`, finite saturation on `|x| > 20` unless B1 triggers.
**Confirmation & Novelty Rules:**
- **CONFIRMED:** Upstream maintainer reproduces/acknowledges the bug within the **21-day** response window. Runner never self-certifies.
- **UNCONFIRMED:** No maintainer reply after 21 days (cannot count toward Rule 5!).
- **KNOWN:** Bug was already reported upstream prior to our test (recorded separately; does not count as newly discovered!).

---

## 5. Phase 0 — Blinded Real-History Gate (Time Box: `<= 7` Days)

- **Exact Sample Size:** Exactly **10** real bug/fix pairs + exactly **5** accepted-change control pairs (from Pool B1 under frozen `mining.py`). If `< 10` or `< 5` eligible pairs exist $\to$ halt as `INSUFFICIENT_EVIDENCE` (do NOT lower the bar).
- **Eligibility:**
  - Bug pair: merged upstream commit modifying **kernel implementation code** to fix a B1–B5 defect.
  - Control pair: merged upstream commit modifying kernel implementation code (accepted numerical/perf/fusion change — **NOT** a bit-identical formatting refactor) that was **not reverted within 180 days**.
- **Exact Outcome Rules:**
  - **Bug pair DETECTED** iff `bad = FAIL` AND `good = PASS`.
  - **Control pair PASS** iff **BOTH** sides `PASS` (`A = PASS` AND `B = PASS`).
  - **`UNRESOLVED`, crash, or timeout NEVER counts as `PASS`** (causes a bug pair miss or a control False Positive!).
- **Hard Pass Gate:** `>= 8 / 10` bug detection, **`0 / 5`** control false positives, `<= 60s/kernel/dtype`.

---

## 6. Phase 1 — Frozen 12-Kernel Strictly-Elementwise Live Audit (Time Box: `<= 14` Days)

Runs **only if Phase 0 passes**. All 12 kernels are strictly elementwise (reductions `LigerRMSNorm` and dynamic `scaled_fp8_quant` are excluded to the non-scored Reserve Appendix) and deduplicated by confirmed dispatch path in Commit B:

| # | Project | Strictly-Elementwise Kernel & Direction | Dtypes |
| :-: | :--- | :--- | :--- |
| 1 | PyTorch CUDA/Inductor | `gelu(approximate='tanh')` forward | `bf16`, `fp16` |
| 2 | PyTorch CUDA/Inductor | `gelu(approximate='tanh')` **backward** (B4) | `bf16`, `fp16` |
| 3 | PyTorch CUDA/Inductor | `gelu(approximate='none')` (`erf`) fwd + **bwd** | `bf16`, `fp16` |
| 4 | PyTorch CUDA/Inductor | `silu` fwd + **bwd** (Eager vs Inductor + odd tails / `x[1:]`) | `bf16`, `fp16` |
| 5 | PyTorch CUDA/Inductor | `mish` fwd + **bwd** | `bf16`, `fp16` |
| 6 | PyTorch CUDA/Inductor | `softplus(beta=1, threshold=20)` fwd + **bwd** | `bf16`, `fp16` |
| 7 | PyTorch CUDA/Inductor | `log_sigmoid` fwd + **bwd** | `bf16`, `fp16` |
| 8 | PyTorch Inductor | Fused `rsqrt` / `exp` / `expm1` / `log1p` (B5 Eager vs Inductor) | `bf16`, `fp16` |
| 9 | PyTorch CUDA | Fixed-scale `float8_e4m3fn` & `float8_e5m2` cast (`scale in {1, 2^-4, 2^4}`) | `fp8`, `bf16` |
| 10 | vLLM *(pin SHA)* | `silu_and_mul` unary slices (`y in {1.0, -1.0, 0.5, max/4}`) | `bf16`, `fp16` |
| 11 | vLLM *(pin SHA)* | `gelu_tanh_and_mul` / `gelu_quick` unary slices | `bf16`, `fp16` |
| 12 | Liger-Kernel / Unsloth *(pin SHA)* | `LigerSwiGLU` / `LigerGEGLU` fwd + **bwd** (confirmed distinct dispatch) | `bf16`, `fp16` |

---

## 7. Single Ordered Decision Rule (Exhaustive & Mutually Exclusive — Rules 1–7)

Evaluated strictly top-to-bottom after the **21-day** maintainer confirmation window (first match wins; unblinded replays or `INSUFFICIENT_EVIDENCE` are capped at best outcome = `OSS_OR_BLOG_ONLY`):

1. **Rule 1 (`VOIDED_RUN`):** Any unlogged post-Commit-A0/A1 change, or any modification to scoring/eligibility/adapter after mining begins $\to$ **VOID**.
2. **Rule 2 (`INSUFFICIENT_EVIDENCE`):** Fewer than `10` eligible bug pairs or `< 5` accepted-change control pairs exist $\to$ stop; cap best outcome at `OSS_OR_BLOG_ONLY`.
3. **Rule 3 (`STOP_PHASE0_FAIL`):** Phase 0 achieves `< 8/10` exact detection, OR `> 0/5` control FP, OR `> 60s/kernel/dtype` $\to$ stop; do NOT run Phase 1.
4. **Rule 4 (`KILL_STANDALONE_PRODUCT`):** Phase 1 finds `0` newly discovered, maintainer-confirmed bugs (B1–B5) missed by Baseline 1 across all 12 kernels $\to$ kill standalone product.
5. **Rule 5 (`OSS_OR_BLOG_ONLY`):** Phase 1 finds `>= 1` newly discovered, maintainer-confirmed bug missed by Baseline 1, **but** `eml-certify` ties Baseline 2a (`equal_scope_float64`) AND Baseline 2b (`independent_mpfr`) on every release decision (zero unique `win_by_method` bugs AND zero written pre-result requested bounds) $\to$ open-source utility / blog post only.
6. **Rule 6 (`ADVANCE_COMMERCIAL_PRODUCT`):** **ALL** of the following hold (blinded Phase 0 passed):
   - `>= 2` newly discovered, maintainer-confirmed bugs across `>= 2` distinct projects missed by Baseline 1,
   - `eml-certify` strictly beats **both** Baseline 2a and Baseline 2b (`win_by_method`) on `>= 1` confirmed bug OR provides a contract bound **requested in writing before results** (with the explicit engineering decision it changes), AND
   - Commercial validation: across **5** WTP interviews (`>= 3` with actual budget-holders), obtain `>= 1` signed LOI, paid pilot, or formal pricing call *(free CI trials are logged separately as `OSS_VALIDATION`, NOT commercial pass)*.
7. **Rule 7 (`OSS_OR_BLOG_ONLY` — Catch-All):** Any outcome not matched by Rules 1–6 (e.g., `1` confirmed bug beating Baseline 2, or technical criteria met without commercial LOI/pilot after a max **7-day** commercial close box) $\to$ release as `OSS_OR_BLOG_ONLY` (do NOT build a commercial product).

---

## 8. Appendix — Quantum FT 2-Hour Published Desk Check (Zero Compute)

- **Fixed 15-Circuit Amy Benchmark List:** `Mod 5_4`, `VBE-Adder_3`, `CSLA-MUX_3`, `CSUM-MUX_9`, `QCLA-Com_7`, `QCLA-Mod_7`, `QCLA-Adder_10`, `Adder_8`, `RC-Adder_6`, `Mod-Red_21`, `Mod-Mult_55`, `GF(2^4)-Mult`, `GF(2^5)-Mult`, `GF(2^8)-Mult`, `HWB_6`.
- **Methods:** `PyZX`, `T-par`, `TODD`, `AlphaTensor-Quantum`, `Quarl`.
- **Completeness Rule:** If **any** of the 15 circuits lacks a comparable published `PyZX` count or best-known SOTA count, mark the overall desk check **`INCONCLUSIVE`**.
- **Metric & Single Frozen Threshold (`10%`):** `headroom = 1 - sum(T_SOTA) / sum(T_PyZX)` (plus median per-circuit headroom). If complete and `<= 10%`, **park the 3-qubit-window plugin commercially** (not a mathematical impossibility proof of global methods). If `> 10%`, the target bar becomes published SOTA.
