# Protocol Deviations Log (`eml-certify` Audit)

All post-Commit-A0 changes to `AUDIT_PROTOCOL_FROZEN.md`, mining rules, contract tables, harness scripts, seeds, or scoring logic MUST be logged here with timestamp, commit SHA, rationale, and scoring impact. Unlogged deviations or any post-mining edit to scoring/eligibility/adapter voids the run.

---

## Deviation Entry #1 — Pre-Mining Commit A2 Amendments (`2026-12-08`, Status: LEGITIMATE PRE-MINING)

**Timing & Blinding Status:** Logged **BEFORE any mining, diff reading, pod rental, or scored run** (`Commit A0 = 7c2aff19`, `Commit A1 = 59b71d87`). Zero Phase 0 or Phase 1 data has been inspected. All amendments fix bugs discovered by dual-partner code review of Commit A1 on synthetic dev-set tests only.

### Amendments Incorporated in Commit A2 (Pool Remains Narrow: `20/13` Strict Primary + Conditional Secondary)

1. **Wrong-Sign / Wrong-Limit Exemption Bug Fixed (GPT Blocker #1 + Claude D1):**
   - *Bug in A1:* `ignore_abs_gt_20_finite` exempted ALL finite checks for `|x| > 20`, allowing wrong-sign outputs (e.g., `-32` when exact is `+32` at zero tolerance) to PASS.
   - *Fix in A2:* **B2 (wrong sign / wrong limit) is NEVER exempted on `|x| > 20`!** Adopted safe finite domain bounds (D1): **B1** (spurious NaN/Inf), **B2** (wrong sign / wrong limit), and **non-finite B4** apply over **`|x| <= 65504.0`**; **B3** (finite tolerance saturation) applies over **`|x| <= 20.0`** (unless `b3_full_domain=True`); replaced `grad_out = max_normal/4` with **`grad_out = 16384.0`** to prevent spurious `a^2 -> inf -> inf*0 = NaN` overflow on both good and bad Triton backward kernels.
2. **Arb `exp(x > 1000)` Spurious `UNRESOLVED` Fixed (GPT Blocker #3):**
   - *Bug in A1:* `_arb_exp_safe` replaced `exp(x > 1000)` with `+inf`, causing `log(1 + exp(1024)) - 1024` (exact answer `0.0`) to return `UNRESOLVED` even at 2048 bits.
   - *Fix in A2:* Removed the `> 1000 -> +inf` truncation; Arb now evaluates `a.exp()` natively and exactly across the full `|x| <= 65504` range (`40 us` per call; `log(1 + exp(1024)) - 1024` resolves cleanly to `0.0` at 256 bits).
3. **Separate FP8 Input Dtype, Output Dtype & Overflow Contract (GPT Blocker #4):**
   - *Fix in A2:* Split `KernelContract` into `input_dtype`, `output_dtype` (defaults to `input_dtype`), and `fp8_overflow_mode in {"ieee_nan", "saturate"}`, enabling exact testing of `bf16 -> fp8_e4m3fn` overflow under both IEEE NaN and saturating contracts.
4. **Two-Input Elementwise Kernel Support & Frozen Formula Table (Claude D2):**
   - *Fix in A2:* Added `is_two_input=True`, `b_slices=(1.0, -1.0, 0.5)` (`GEGLU`/`SwiGLU` `act(a)*b`, scoring `da` only on B4; `DyT` forward-only), a frozen formula lookup table (`FROZEN_CONTRACT_FORMULAS`), and dev-set test `tanh(a) * b`.
5. **Conditional B4 `grad_out` Tolerance Scaling (GPT Blocker #5):**
   - *Fix in A2:* `bwd_atol_per_unit_grad` defaults to **`False`**; `max(1, |grad_out|)` scaling applies ONLY when the upstream contract explicitly specifies backward `atol` per unit of `grad_out`.
6. **Baseline 1 Upstream Status & Realistic Random Distribution (GPT Blocker #6 + Claude D3):**
   - *Fix in A2:* Missing `upstream_test_fn=None` now records **`"NOT_RUN"`** (never `"MISSED"`); exceptions record **`"CRASH"`**. Baseline 1b (`random_20seed`) draws strictly from **`randn(σ = 1.0)`** (or mapped into open `(0, 1)` via `sigmoid(randn)` when `domain=(0,1)`).
7. **Baseline 2a Stable `float64` & Baseline 2b Oracle Cross-Check Role (GPT Blocker #7/#8 + Claude D4):**
   - *Fix in A2:* Preserved `log1p` and `expm1` as native tokens (`torch.log1p`, `torch.expm1`) in Baseline 2a so float64 does not lose precision via naive expansion. Reassigned Baseline 2b (MPFR 4.2.2) strictly to an **oracle cross-check** over both forward and backward recorded bits: any Arb-vs-MPFR disagreement voids findings on that point (`Rule 1 VOIDED_RUN`). "Beats Baseline 2" in Rules 5–6 is judged strictly against **Baseline 2a (`equal_scope_float64`)**.
8. **Arb Reference Table Caching & `B5_UNSUPPORTED` (Claude D5 & D6):**
   - *Fix in A2:* Added optional disk/memory Arb reference table cache (`cache_dir`), defining `"warm CI"` (`<= 60s/kernel/dtype`) as running with cached reference tables. Clean strided-input rejection (`ValueError`/`RuntimeError`/`AssertionError` mentioning `"contiguous"`/`"stride"`) now records **`B5_UNSUPPORTED`** instead of `CRASH`/`FAIL`.
9. **Curator Blinding, Bounded 180-Day Control Rule & Headless GPG (GPT Blocker #9 + Claude D7 & D8):**
   - *Fix in A2:* `mining.py` now enforces bounded 180-day control check (`commit_date + 180d <= UNTIL_ISO`), excludes any control file receiving a bug-fix commit in the following 180 days (D7), copies wrappers to strictly opaque `pair_XX_A.py` / `pair_XX_B.py` names (zero SHA/parent/fixed path leaks), uses `gpg --batch --yes --pinentry-mode loopback`, and requires explicit `fixed_scale_verified=True` on any `fp8.py` candidate. Curator and Scorer run sequentially with Curator directory deleted before Scorer starts; `CRASH` after Commit B is final.
10. **Scorer Hardening Against Fake Inputs (GPT Blocker #2 + Claude D8):**
    - *Fix in A2:* `score_audit.py` now requires **exactly 10 unique bug `pair_id`s** and **5 unique control `pair_id`s** (rejects duplicates), validates `0 < max_wall_s_per_dtype` and finiteness, verifies `sealed_manifest` pair IDs when supplied, defaults `blinded` to **`False`** (requiring explicit `curator_attestation_present == True`), enforces `b1_upstream_status == "MISSED"` (never `"NOT_RUN"`/`"CRASH"`), voids on Arb/MPFR oracle disagreement, and requires **12 unique `kernel_id`s** before emitting `KILL_STANDALONE_PRODUCT`.
