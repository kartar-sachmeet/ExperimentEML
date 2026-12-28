# Pre-Registration: Direction A — Option A (`final_norm → lm_head` Offline SmoothQuant, Fixed `α = 0.5`)

- **Date:** 26 December 2026 (Locked prior to any Option A GPU spend; `fresh_v3.jsonl` remains **100% untouched**)
- **Status:** `PREREGISTERED_AWAITING_APPROVAL` (`$0` CPU implementation & tests ready; awaiting `t140` audit & explicit founder spend approval)
- **Triggering Evidence:** [EXACT_BLOCK_GAP_ABLATION.md](EXACT_BLOCK_GAP_ABLATION.md) (`t140`-audited Phase 1) showed `final_norm + lm_head` is the **only tested component with a resolved gain in all three regimes**:
  - `Qwen2.5-7B` unsmoothed (`cal_eval_32`): `-0.012345 [-0.01776, -0.00720]`
  - `Qwen2.5-7B` smoothed (`cal_eval_64`): **`-0.008042 [-0.01079, -0.00531]`** (taking Qwen to `+0.00483 [-0.00066, +0.01014]` vs BF16)
  - `Llama-3.1-8B` (`cal_eval_32`): **`-0.003905 [-0.00606, -0.00182]`**
- **Implementation & Tests:** [qat_log8.py](../../experiments/log8_7b_heldout/qat_log8.py) (`smooth_final_head`), [run_block_gap_ablation.py](../../experiments/log8_7b_heldout/run_block_gap_ablation.py) (`--phase option_a`), [launch_block_gap_runpod.py](../../experiments/log8_7b_heldout/launch_block_gap_runpod.py) (`--phase option_a`), [test_block_gap_ablation.py](../../tests/test_block_gap_ablation.py).

---

## 1. Exact Zero-Cost Hardware Intervention (`0` Extra Bytes, `0` Extra Cycles, `0` RTL Changes)

`qat_log8.smooth_channels` previously smoothed only the 3 decoder-layer boundaries (`input_layernorm → q/k/v`, `post_attention_layernorm → gate/up`, `up → down`) and **omitted `model.norm → lm_head`**.

Option A applies the exact same SmoothQuant diagonal scaling at fixed **`α = 0.5` (no sweep)** to `model.norm → lm_head`:
$$s_j = \operatorname{clamp}\!\left(\frac{(\max_t |x_{t,j}|)^{0.5}}{(\max_v |W_{v,j}|)^{0.5}},\; 10^{-3},\; 10^{3}\right), \qquad \gamma^{\text{final}}_j \leftarrow \gamma^{\text{final}}_j / s_j, \qquad W^{\text{head}}_{:,j} \leftarrow W^{\text{head}}_{:,j} \cdot s_j$$

**Pre-Launch Structural Checks Verified on Pinned Checkpoints (26 Dec 2026):**
- `Qwen/Qwen2.5-7B@d149729398750b98c0af14eb82c78cfe92750796`: `tie_word_embeddings = False` (`hidden = 3584`, `vocab = 152064`)
- `meta-llama/Llama-3.1-8B@d04e592bb4f6aa9cfee91e2e20afa771667e1d4b`: `tie_word_embeddings = False` (`hidden = 4096`, `vocab = 128256`)
- `smooth_final_head` enforces a hard runtime guard refusing any checkpoint with `tie_word_embeddings == True` or shared storage (`lm_head.weight.data_ptr() == embed_tokens.weight.data_ptr()`).
- Exact in real arithmetic and approximate after BF16 rounding (verified on CPU in `test_option_a_smooth_final_head_preserves_bf16_guards_ties_and_runs_smoke`, and checked live on-GPU via isolated head-only `option_a_bf16_check − baseline_bf16_check`, with decoder BF16 re-rounding reported separately).

---

## 2. Protocol & Locked Pass / Stop Rule

- **Splits (strictly disjoint inside `calibration_v1.jsonl`; `fresh_v3.jsonl` UNTOUCHED):**
  - Fit scales strictly on **`cal_fit` (`cal[0::2]`, `64` docs)**.
  - Score every arm on ALL `64` odd docs **`cal_eval_64` (`cal[1::2]`, `64` docs)** for **both** models.
- **Arms per model (`cal_eval_64`, exact-integer `r1_full_block_log8.Block("center8")`, zero-fallback compiled Triton):**
  - **`Qwen2.5-7B`:** `BF16`, `baseline_bf16_check` *(BF16 after decoder `α=0.5`, before head smoothing)*, `baseline_exact` (`decoder α=0.5, head α=0.0`), `option_a_bf16_check` *(BF16 after decoder `α=0.5` + head `α=0.5`)*, `option_a_head_smooth` (`decoder α=0.5, head α=0.5`).
  - **`Llama-3.1-8B`:** `BF16` *(also serves as `baseline_bf16_check` since `decoder α=0.0`)*, `baseline_exact` (`decoder α=0.0, head α=0.0`), `option_a_bf16_check`, `option_a_head_smooth` (`decoder α=0.0, head α=0.5`).
- **Locked Decision Rule (`10,000`-resample paired bootstrap 95% CI on `cal_eval_64`; exact two expected keys `qwen2.5-7b` & `llama3.1-8b` and exact `n = 64` docs per arm required; `--smoke` always returns `SMOKE_NON_DECISIONAL`):**
  - **`INCOMPLETE_NON_DECISIONAL`:** Missing either model key or `n_docs != 64`.
  - **`BF16_CHECK_FAILED`:** Either model fails untied-embedding check OR isolated head-only BF16 shift `|mean(option_a_bf16_check − baseline_bf16_check)| >= 0.003` nats (kept distinct from a scientific `STOP`; decoder BF16 re-rounding `baseline_bf16_check − BF16` is reported separately).
  - **`STOP_OPTION_A_REPORT_CURRENT`:** Fails resolved improvement (`NLL(option_a_head_smooth) − NLL(baseline_exact)` 95% CI upper bound `< 0.0`) on either model.
  - **`IMPROVED_NOT_READY`:** Resolved improvement on **BOTH** models, but `NLL(option_a_head_smooth) − NLL(BF16)` 95% CI upper bound is `>= +0.020` on at least one model → keep `fresh_v3` locked (Option B — `k=2` two-term Log8 on `lm_head` only, stating its `+7.1%` Qwen / `+6.5%` Llama weight-traffic cost — is a separate decision).
  - **`ADVANCE_OPTION_A_TO_FRESH_V3`:** Resolved improvement (`CI upper < 0.0`) **AND** Phase 2 readiness (`option_a_vs_bf16` 95% CI upper `< +0.020`) on **BOTH** `Qwen2.5-7B` and `Llama-3.1-8B`.
- **Pre-Registered Statistical Power / Readiness Disclosure (`Llama-3.1-8B` Risk, Per `t140` Audit):**
  - Resampling Phase 1's 32-doc `Llama-3.1-8B` per-doc scores shows that even with `final_norm + lm_head` fully in BF16 (`+0.01405` vs BF16), Llama's chance of clearing 95% CI upper `< +0.020` is roughly `~51%` at `n = 64` and `~66%` at `n = 96` (vs `~11%` / `~14%` unchanged). Because pure integer Option A will likely recover only part of the BF16 head gain, **`IMPROVED_NOT_READY` on Llama is a realistic, expected outcome** — the `+0.020` readiness threshold is locked and **will NOT be loosened post-hoc**.

---

## 3. Single GPU Cost Quote (Anchored to Live Phase 1 A40 Timings)

- **Measured Phase 1 SECURE `NVIDIA A40` speed:** `453 s` per 64-doc integer arm (incl. one-off CPU weight encode), `8–9 s` per BF16 arm, `~90 s` prefetch/setup.
- **Option A workload:** `4` 64-doc exact-integer arms + `5` BF16 arms ≈ **`~32.7 min` expected (`~$0.32` at `$0.59/hr`)**.
- **Exact Launch Settings (Awaiting `t140` Audit & Direct Founder Approval):**
  - `--phase option_a --cloud-type SECURE --gpu-id "NVIDIA A40" --max-hourly-usd 0.60 --max-runtime-seconds 3600`
  - **Single Hard Cap:** **`1.0 h` (`3,600 s`) at `<= $0.60/hr` = `$0.59` live / `$0.60` max** (`max_projected_seconds = 3,060 s = 51 min`).
