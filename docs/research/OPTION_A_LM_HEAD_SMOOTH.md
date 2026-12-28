# Direction A — Option A Report: Extending Offline SmoothQuant (`α = 0.5`) to `final_norm → lm_head`

- **Date:** 26 December 2026 (Independently audited by `t140`: all 64-doc means/CIs and bit-exact Phase 1 overlap reproduced)
- **Pre-Registration (Locked Before GPU Run, Commit `69d4ad8`):** [OPTION_A_LM_HEAD_SMOOTH_PREREGISTRATION.md](OPTION_A_LM_HEAD_SMOOTH_PREREGISTRATION.md)
- **Raw Machine-Readable Ledger:** [OPTION_A_LM_HEAD_SMOOTH.json](OPTION_A_LM_HEAD_SMOOTH.json) · **Triggering Phase 1 Report:** [EXACT_BLOCK_GAP_ABLATION.md](EXACT_BLOCK_GAP_ABLATION.md)
- **Hardware & Billing:** RunPod SECURE `NVIDIA A40` (`48 GB`, pod `t6erjkhqpznp5p`, `$0.59/hr`, `1,999.96 s` runner / `34m 48s` total wall time ≈ **`~$0.34`**; steady-guard projected `1,946.5 s` / `1,985.2 s` — within `0.7%`). Verified terminated: **`0` active RunPod pods**.
- **Scope & Confirmation Split Hygiene:** This run measures **software-simulated exact-integer `r1_full_block_log8.Block("center8")` accuracy** (not physical hardware execution). `fresh_v3.jsonl` (SHA-256 `34304e61f8be810703d1ef3ce77efd754b3256db1e2c3cad6b3536d9040e9b5a`) remains **100% untouched**. All scales were fit strictly on `cal_fit` (`cal[0::2]`, `64` docs) and scored on ALL `64` odd docs `cal_eval_64` (`cal[1::2]`).

---

## 1. Executive Verdict (`STOP_OPTION_A_REPORT_CURRENT` — Resolved Improvement on `Qwen2.5-7B` Calibration Docs, Unresolved on `Llama-3.1-8B`)

1. **`Qwen2.5-7B` — Resolved Improvement on Calibration Documents (`IMPROVED`, `phase2_ready = True` on `cal_eval_64`):**
   - Extending fixed offline `SmoothQuant (α = 0.5)` to `model.norm → lm_head` (**`0` extra runtime bytes, `0` extra cycles, `0` RTL changes, `0` training steps**) reduced exact-integer `Block("center8")` NLL by **`-0.008292 [-0.012467, -0.004281]`** (`1.600422 → 1.592129`).
   - Against `BF16` (`1.587548`), `option_a_head_smooth` reached **`+0.004581 [-0.001222, +0.010068]`** (upper 95% CI `+0.01007 < +0.020`).
   - **Cross-phase comparison vs Phase 1 float head (`smooth_c8_lm_head_float = 1.592380`, same 64 docs):** `Option A − Phase 1 float head = -0.000251 [-0.003147, +0.002556]` — **no resolved difference from a BF16 `final_norm + lm_head`**.
   - **Optimism disclosure (required):** Phase 1 selected `final_norm + lm_head` using these exact same 64 calibration documents (`cal_eval_64`), and earlier held-out splits (`heldout_96`, `fresh_48`) put decoder-smoothed Qwen around `~+0.020` vs `+0.01287` here. The `+0.00458` calibration figure is therefore likely optimistic until confirmed on unseen documents.
   - Isolated head-only BF16 re-rounding was `+0.000168` (`< 0.003` tol; decoder BF16 re-rounding `-0.000402`), with untied embeddings verified.
2. **`Llama-3.1-8B` — Honest Unresolved Result (`UNRESOLVED`, Not Phase-2 Ready):**
   - On `Llama-3.1-8B` (decoder layers unsmoothed `α = 0.0`), smoothing `model.norm → lm_head` (`α = 0.5`) moved exact-integer NLL from `2.016951` (`+0.019315`) to `2.016230` (`+0.018595 [+0.011492, +0.026907]` vs BF16 `1.997635`): **`option_a_minus_baseline = -0.000720 [-0.002760, +0.001333]` (`UNRESOLVED`)**, failing both the resolved-improvement check and the `< +0.020` upper-CI readiness bar (`+0.02691 >= +0.020`).
   - **Cross-phase comparison on the `32` docs shared with Phase 1 (`cal_eval_32`):** `Option A − baseline = +0.000071 [-0.002684, +0.002809]` (`UNRESOLVED`), and **`Option A` is statistically WORSE than Phase 1's float head (`c8_lm_head_float`) by `+0.003977 [+0.001816, +0.006160]`**.
   - Isolated head-only BF16 re-rounding was `+0.000048` (`< 0.003` tol), with untied embeddings verified.
3. **Locked Pre-Registered Joint Decision:** **`STOP_OPTION_A_REPORT_CURRENT`**. Because the locked two-model decision rule requires resolved improvement **and** `< +0.020` upper CI on **both** models, we do **not** advance Option A to frozen `fresh_v3` as a cross-model fix.
   - **Unverified hypothesis for the Qwen-vs-Llama split:** We hypothesize that `Qwen2.5-7B` has stronger per-channel activation outliers into `lm_head` (which diagonal smoothing migrates into weights) while `Llama-3.1-8B`'s float-head gain (`-0.00391`) reflects general precision rather than channel outliers. Per-channel `lm_head` input maxima were not logged in this run, so this mechanism remains a **hypothesis** rather than a measured cause.

---

## 2. Complete Quantitative Results (`cal_eval_64`, `n = 64` Docs, `10,000`-Resample Paired Bootstrap)

| Model | Decoder / Head `α` | Untied & Head BF16 Δ (`<0.003`) | `BF16` NLL | `baseline_exact` (Δ vs BF16 `[95% CI]`) | `option_a_head_smooth` (Δ vs BF16 `[95% CI]`) | Option A − Baseline `[95% CI]` | Option A − P1 Float Head `[95% CI]` | Status |
|---|---|---|---:|---:|---:|---:|---:|---|
| **`Qwen2.5-7B`** | `0.5 / 0.5` | `True` / `+0.000168` (dec `-0.000402`) | `1.587548` | `1.600422` (`+0.012873 [+0.00678, +0.01887]`) | **`1.592129` (`+0.004581 [-0.00122, +0.01007]`)** | **`-0.008292 [-0.01247, -0.00428]`** | `-0.000251 [-0.00315, +0.00256]` *(64d)* | **`IMPROVED`** |
| **`Llama-3.1-8B`** | `0.0 / 0.5` | `True` / `+0.000048` (dec `0.000000`) | `1.997635` | `2.016951` (`+0.019315 [+0.01214, +0.02760]`) | `2.016230` (`+0.018595 [+0.01149, +0.02691]`) | `-0.000720 [-0.00276, +0.00133]` | `+0.003977 [+0.00182, +0.00616]` *(32d)* | `UNRESOLVED` |

---

## 3. Clean Next Options (Frozen `fresh_v3` Still Untouched)

1. **Report the verified split finding as-is (`$0`):** Stop Option A per the locked two-model rule and preserve `fresh_v3` completely untouched for both models.
2. **Optional narrower `Qwen2.5-7B`-only confirmation on `fresh_v3` (ONLY if explicitly requested by the founder, per `t140` audit):** Write a **new, narrower pre-registration** explicitly disclosing that it follows a failed two-model rule, score **`Qwen2.5-7B` ONLY** on `fresh_v3` (so `fresh_v3` stays 100% unseen for `Llama-3.1-8B`, and do NOT bundle Option B for Llama into it), with primary gate `Option A vs BF16` 95% CI upper `< +0.020` and secondary gate `Option A − baseline` 95% CI upper `< 0.0`.
