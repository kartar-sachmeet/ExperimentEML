# Centered `FP8-E4M3` Control vs `Log8-center8` (`Qwen2.5-7B` & `Llama-3.1-8B`)

- **Date:** 26 December 2026
- **Pre-Registration:** [CENTERED_FP8_PREREGISTRATION.md](CENTERED_FP8_PREREGISTRATION.md) (§5 decision rule & `±0.005` nats practical tie margin unchanged; explicit founder-approved cloud deviation from SECURE-only to COMMUNITY cloud documented in §6 below)
- **Primary Evidence JSON:** [CENTERED_FP8_CONTROL.json](CENTERED_FP8_CONTROL.json) (`153 KB`, atomic per-arm checkpointed GPU output; records `205.74 s` evaluation runtime, Step 0 diagnostics, harness anchors, per-doc NLLs, and all paired CIs/verdicts)
- **Runner & Launcher:** [run_centered_fp8_control.py](../../experiments/log8_7b_heldout/run_centered_fp8_control.py) · [launch_centered_fp8_runpod.py](../../experiments/log8_7b_heldout/launch_centered_fp8_runpod.py) · [test_centered_fp8_control.py](../../tests/test_centered_fp8_control.py) (`14/14` CPU/bundle/security tests PASS)
- **Run Provenance (from launcher logs & `scripts/runpod_manager.py list`, not stored inside JSON):** RunPod COMMUNITY `NVIDIA L40S` (`$0.79/hr`, founder-authorized override of the SECURE-only default; pod `ik7bg6uo1lfir5`, `13m 21s` pod wall time including model download = `~$0.18`; `~$0.21` combined with the `2m 56s` halted `L40S` anchor attempt `m9g4gupobf9gz6` at `$0.79/hr`; verified terminated with `0` active pods via `scripts/runpod_manager.py list`). Per launcher execution & unit-tested isolation, account `RUNPOD_API_KEY` was not transmitted over SSH and transient `HF_TOKEN` was deleted prior to offline evaluation (`HF_HUB_OFFLINE=1 --local-files-only`).
- **Scope Disclosure:** Phase 1 (`--skip-gsm8k`) evaluated all 8 matched zero-training arms on `fresh_v2` (`96` paired docs / `12,288` targets per model) under identical **floating-point simulated-format `uniform_quant_hooks`** (decoder `nn.Linear` + post-RoPE `Q, K, V` with FP32 attention; BF16 RMSNorm, SwiGLU, and `lm_head`). This compares simulated 8-bit formats on an exact apples-to-apples footing; it does **not** measure exact integer hardware `Block` execution or `gsm8k_300_v2` (optional Phase 2; prior `0/300` vs `251/300` GSM8K numbers come from [LOG8_7B_GAPS_RESOLUTION.md](LOG8_7B_GAPS_RESOLUTION.md) under uncentered FP8).

---

## 1. Executive Summary & Honest Scientific Answer

**Core question:** *When key centering (`k - k[0]`) is applied identically to both formats on `fresh_v2`, does `Log8-center8` retain an accuracy advantage over `FP8-E4M3`, or does key centering account for the `~1.9`-nat collapse of uncentered `FP8-E4M3` on `Qwen2.5-7B`?*

**Answer:** **Key centering (`k - k[0]`) eliminated `99.62%` (`1.904818 / 1.912027`) of `FP8-E4M3`'s own excess `fresh_v2` NLL over `BF16` on `Qwen2.5-7B`, and across the 4 pre-registered `FP8-centered − Log8-center8` contrasts, 3 are `UNRESOLVED` and 1 (`Qwen2.5-7B` smoothed, `α=0.5`) is `LOG8_MORE_ACCURATE`.**

1. **Step 0 (`28/28` Qwen layers, `32/32` Llama layers, `0` non-finite values, `0.0%` raw `abs(x) >= 448` saturation) found no implementation bug in `fp8_e4m3_dequant` and is consistent with key DC-offset erasure.** On `Qwen2.5-7B` (pooled over the first calibration batch of 2 documents), uncentered `FP8-E4M3` suffers massive `Δk` distortion (`Layer 0` `raw_amax = 172.0` vs `centered_amax = 10.78`, `Δk` relative error `57.44%`; `Layer 27` `raw_amax = 420.0` vs `centered_amax = 14.75`, `Δk` relative error `73.23%`), collapsing calibration NLL (`2.138 → 4.612`) and producing repetitive calibration traces (`"Valkyria 3yria 3 lit 3 lit..."`). Subtracting `k[0]` cuts `FP8-E4M3`'s `Δk` error `23.4×–31.3×` (`57.44% → 2.46%` at Layer 0, `73.23% → 2.34%` at Layer 27), restores coherent calibration generation across all 4 prompts (matching `BF16` token-for-token on prompts 1–2), and drops `fresh_v2` NLL from `4.011136` (`+1.912027` vs `BF16`) to `2.106318` (`+0.007209` vs `BF16`). *(Uncentered `Log8` and uncentered `INT8` `fresh_v2` arms were not run in this study; Step 0 measured uncentered vs centered `Δk` error for all three formats.)*
2. **Pre-registered head-to-head verdicts on `fresh_v2` (`96` paired docs/model, §5 rule, `±0.005` nats practical tie margin — no win or tie claimed for `UNRESOLVED` contrasts):**
   - **`Qwen2.5-7B` unsmoothed (`FP8-E4M3-centered − Log8-center8`):** `+0.002475` nats `[-0.002585, +0.007672]` → **`UNRESOLVED`** (do not claim a win or a tie).
   - **`Qwen2.5-7B` smoothed (`α=0.5`, `SmoothFP8-centered − SmoothLog8-center8`):** **`+0.006993` nats `[+0.001903, +0.012150]`** → **`LOG8_MORE_ACCURATE`** *(the sole statistically significant contrast; note its 95% CI spans `+0.005` and the within-format `SmoothLog8 − Log8` shift itself has 95% CI `[-0.009359, +0.000636]`, crossing zero)*.
   - **`Llama-3.1-8B` unsmoothed (`FP8-E4M3-centered − Log8-center8`):** `-0.005555` nats `[-0.011470, +0.000366]` → **`UNRESOLVED`** (do not claim a win or a tie).
   - **`Llama-3.1-8B` smoothed (`α=0.5`, `SmoothFP8-centered − SmoothLog8-center8`):** `-0.003104` nats `[-0.007671, +0.001506]` → **`UNRESOLVED`** (do not claim a win or a tie).
3. **Joint accuracy + 45 nm silicon energy implication:** Exact 31-bit `FP8-E4M3` uses **15.1% less extracted-SDF energy per MAC** than 29-bit `Log8` in 45 nm Nangate45 (`2.9633` vs `3.4916 pJ/MAC`; `Log8-29b` beats non-Booth `INT8-29b` `5.4212 pJ` by `-35.59%` and `INT8-Booth 29b` `6.0755 pJ` by `-42.53%`, [R2_ACCUM_AND_ADDER_TREE_STUDY.md](R2_ACCUM_AND_ADDER_TREE_STUDY.md)). Once `k - k[0]` key centering is applied identically to both formats on `fresh_v2`, the `1.9`-nat Qwen collapse disappears and **this experiment does not establish a general accuracy advantage for `Log8` over centered `FP8-E4M3`** (only smoothed Qwen cleared zero in Log8's favor; the other 3 contrasts are `UNRESOLVED`, with both Llama point estimates favoring FP8).

---

## 2. Pre-Registered Primary Verdicts (`fresh_v2`, `N = 96` Paired Docs / `12,288` Targets)

Decision rule locked in [CENTERED_FP8_PREREGISTRATION.md](CENTERED_FP8_PREREGISTRATION.md) §5: $\Delta_{\text{NLL}} = \operatorname{NLL}(\text{FP8-centered}) - \operatorname{NLL}(\text{Log8-center8})$, 10,000-resample paired bootstrap 95% CI (`seed = 20261225`), practical tie margin $\pm 0.005$ nats. Per §5, any interval crossing `0` and extending outside `[-0.005, +0.005]` is strictly `UNRESOLVED` (neither a win nor a tie).

| Model | Paired Contrast (`FP8 − Log8`) | `FP8` NLL | `Log8` NLL | `ΔNLL` (`FP8 − Log8`) | 95% Paired Bootstrap CI | Pre-Registered §5 Verdict |
|---|---|---:|---:|---:|---|---|
| **`Qwen2.5-7B`** | `FP8-E4M3-centered − Log8-center8` | `2.106318` | `2.103843` | `+0.002475` | `[-0.002585, +0.007672]` | **`UNRESOLVED`** |
| **`Qwen2.5-7B`** | `SmoothFP8-centered − SmoothLog8-center8` (`α=0.5`) | `2.106565` | `2.099572` | `+0.006993` | `[+0.001903, +0.012150]` | **`LOG8_MORE_ACCURATE`** |
| **`Llama-3.1-8B`** | `FP8-E4M3-centered − Log8-center8` | `2.129386` | `2.134940` | `-0.005555` | `[-0.011470, +0.000366]` | **`UNRESOLVED`** |
| **`Llama-3.1-8B`** | `SmoothFP8-centered − SmoothLog8-center8` (`α=0.5`) | `2.131613` | `2.134717` | `-0.003104` | `[-0.007671, +0.001506]` | **`UNRESOLVED`** |

---

## 3. Full 8-Arm `fresh_v2` Results vs `BF16`

All 8 arms ran on the identical `uniform_quant_hooks` FP32-attention harness (zero training; `α = 0.5` SmoothQuant diagonal scaling fit strictly on `calibration_v1.jsonl` for all three smoothed arms; pinned revisions `Qwen/Qwen2.5-7B@d14972939875...` and `meta-llama/Llama-3.1-8B@d04e592bb4f6...`).

| Arm | `Qwen2.5-7B` NLL | `Qwen Δ vs BF16` `[95% CI]` | `Llama-3.1-8B` NLL | `Llama Δ vs BF16` `[95% CI]` |
|---|---:|---|---:|---|
| `BF16` (FP32 attn) | `2.099109` | `0.000000` *(anchor `2.098996`, diff `0.000113`)* | `2.117899` | `0.000000` *(anchor `2.117208`, diff `0.000691`)* |
| `Log8-center8` | `2.103843` | `+0.004734` `[+0.000770, +0.008744]` | `2.134940` | `+0.017042` `[+0.011390, +0.023193]` |
| `FP8-E4M3-uncentered` | `4.011136` | `+1.912027` `[+1.774085, +2.067253]` | `2.130662` | `+0.012763` `[+0.007492, +0.018591]` |
| `FP8-E4M3-centered` | `2.106318` | `+0.007209` `[+0.003454, +0.010965]` | `2.129386` | `+0.011487` `[+0.005602, +0.017805]` |
| `INT8-centered` | `2.127556` | `+0.028447` `[+0.022615, +0.034057]` | `2.145639` | `+0.027740` `[+0.021125, +0.034596]` |
| `SmoothLog8-center8 (α=0.5)` | `2.099572` | `+0.000463` `[-0.003221, +0.004036]` | `2.134717` | `+0.016818` `[+0.011968, +0.021977]` |
| `SmoothFP8-centered (α=0.5)` | `2.106565` | `+0.007456` `[+0.003341, +0.011767]` | `2.131613` | `+0.013714` `[+0.008645, +0.019225]` |
| `SmoothINT8-centered (α=0.5)` | `2.124426` | `+0.025317` `[+0.020303, +0.030387]` | `2.151469` | `+0.033570` `[+0.027351, +0.039787]` |

**Key observations across all 8 arms:**
- **Key centering removes `99.62%` of `FP8-E4M3`'s excess NLL on `Qwen2.5-7B`:** `FP8-E4M3` excess over `BF16` drops from `+1.912027` to `+0.007209` (`1.904818 / 1.912027 = 99.62%`).
- **Linear `INT8-centered` trails both centered `FP8-E4M3` and `Log8-center8` on both models:** `INT8-centered` excess over `BF16` (`+0.028447` Qwen, `+0.027740` Llama) is `3.95×` higher than `FP8-E4M3-centered` and `6.01×` higher than `Log8-center8` on `Qwen2.5-7B`, and `2.41×` / `1.63×` higher on `Llama-3.1-8B`.
- **Within-format smoothing (`α=0.5`) effects:** On `Qwen2.5-7B`, `SmoothLog8-center8` shifted `-0.004271` nats relative to `Log8-center8` (paired 95% CI `[-0.009359, +0.000636]`, crossing zero), while `SmoothFP8-centered` shifted `+0.000247` nats relative to `FP8-E4M3-centered` (95% CI crosses zero). On `Llama-3.1-8B`, both `SmoothLog8 − Log8` (`-0.000224`) and `SmoothFP8 − FP8` (`+0.002227`) have 95% CIs crossing zero.

---

## 4. Step 0 Calibration-Only Diagnostic: Why Uncentered `FP8-E4M3` Collapsed

Before scoring any test item, Step 0 verified `fp8_e4m3_dequant` unit sanity (`passed = true`, bit-identical to `compare_baselines.fp8_e4m3_dequant`) and instrumented **100% of decoder layers** (`28/28` Qwen, `32/32` Llama; `14` linear calls and `2` attention calls per layer on `cal_ids[:4]`). Key DC-offset metrics below are pooled across the first calibration batch of 2 documents (not per-head) and compute `||center(Q(k)) - Δk|| / ||Δk||`; generation logit non-finite checks are recorded at the first generation step.

| Metric (Calibration Split Only) | `Qwen2.5-7B` (`28/28` layers) | `Llama-3.1-8B` (`32/32` layers) |
|---|---:|---:|
| Non-finite weights / activations / first-step gen logits | `0` / `0` / `0` | `0` / `0` / `0` |
| Raw `abs(x) >= 448` saturation rate (linear & keys) | `0.000000` | `0.000000` |
| Aggregate scaled-at-448 peak rate (linear / keys) | `0.000176` / `0.007845` | `0.000183` / `0.007866` |
| `bf16_cal_nll_mean` → `fp8_uncentered_cal_nll_mean` | `2.1380` → **`4.6120`** (`+2.4740`) | `1.9806` → `1.9896` (`+0.0090`) |
| Layer 0 key `raw_amax` → `centered_amax` (`k0_norm`) | `172.0` → `10.781` (`855.33`) | `10.562` → `10.457` (`47.84`) |
| Layer 0 `FP8` `Δk` rel error: uncentered → centered | **`57.44%`** → **`2.46%`** (`23.4×` lower) | `2.52%` → `2.56%` |
| Last layer key `raw_amax` → `centered_amax` (`k0_norm`) | L27: `420.0` → `14.750` (`1302.04`) | L31: `16.250` → `19.312` (`14.83`) |
| Last layer `FP8` `Δk` rel error: uncentered → centered | L27: **`73.23%`** → **`2.34%`** (`31.3×` lower) | L31: `2.19%` → `2.30%` |
| Last layer `Log8` `Δk` rel error: uncentered → centered | L27: **`79.45%`** → **`2.19%`** (`36.3×` lower) | L31: `2.07%` → `2.19%` |

**Calibration generation trace confirmation (`Qwen2.5-7B`, 4 prompts):**
- `FP8-E4M3-uncentered` degraded into repetition/gibberish on all 4 prompts (e.g., Prompt 0: `" Valkyria 3yria 3 lit 3 lit  lit  lit  lit..."`; Prompt 2: `". known. She. The series of was first first first... series series series..."`).
- `FP8-E4M3-centered` produced fluent text on all 4 prompts, matching `BF16` and `Log8-center8` **token-for-token** on Prompts 1 & 2 (`" .\nThe Tower Building of the Little Rock Arsenal..."`, `" .\nCicely Mary Barker ( 28 June 1895 -- 16 February 1973 )..."`), with minor factual/wording variations on Prompts 0 & 3.
- On `Llama-3.1-8B` (no large `k_proj.bias`), uncentered `FP8-E4M3`, centered `FP8-E4M3`, and `Log8-center8` all had `~2.0%–2.6%` key error and fluent calibration traces.

---

## 5. Harness Anchor Check & Float-Hook vs Exact-Integer `Block` Comparison

| Model | `BF16` Hook NLL | Known Exact `BF16` Anchor | `abs(Diff)` | `Log8-center8` Hook NLL (`Δ vs BF16`) | Known Exact-Integer `Block` NLL (`Δ vs BF16`) | `Block − Hook` Gap |
|---|---:|---:|---:|---:|---:|---:|
| **`Qwen2.5-7B`** | `2.099109` | `2.098996` | `0.000113` | `2.103843` (`+0.004734`) | `2.163102` (`+0.064106`) | **`+0.059259`** |
| **`Llama-3.1-8B`** | `2.117899` | `2.117208` | `0.000691` | `2.134940` (`+0.017042`) | `2.137884` (`+0.020675`) | `+0.002944` |

*(Benign rounding note: on `Llama-3.1-8B`, the unrounded paired contrast `Log8-center8 − BF16` is `+0.017042`, while the difference of 6-decimal rounded anchor means is `+0.017041`.)*

**Harness scope distinction (not causally ablated):**
- On `Qwen2.5-7B`, exact-integer `Block("center8")` (`2.163102`, `+0.064106` over its exact `BF16` `2.098996`) sits `0.059259` nats above float-hook `Log8-center8` (`2.103843`, `+0.004734` over hook `BF16` `2.099109`) — i.e. `0.059259 / 0.064106 = 92.44%` of `Block`'s excess (`92.62%` via `1 - 0.004734/0.064106`, differing slightly due to the `0.000113` BF16 baseline difference). On `Llama-3.1-8B`, the `Block − Hook` gap is only `0.002944` nats.
- Code differences between `r1_full_block_log8.Block` and `uniform_quant_hooks` include integer `Block.norm` (pre-norm Log8 quantization of `x` and `gamma`), quantized `final_norm` + `lm_head`, quantized softmax probabilities `P`, integer `SwiGLU`, `Q14` LUT dot-product accumulation, and integer residual rounding. **Because per-component ablations were not run, we do not causally attribute the `0.059259`-nat gap to any single subset of these components.**
- All 8 arms in this study share the exact same floating-point `uniform_quant_hooks`, making the simulated-format comparison apples-to-apples while remaining distinct from full exact-integer hardware execution (an exact-integer FP8 `Block` has not been built or measured).

---

## 6. Disclosures, Deviations & Audit Notes

1. **Already-seen data disclosure:** `BF16` and `Log8-center8` on `fresh_v2` were previously observed in [LOG8_7B_GAPS_RESOLUTION.md](LOG8_7B_GAPS_RESOLUTION.md) (under exact-integer `Block`). Zero hyperparameters, smoothing alphas (`0.5` fixed in advance), or scales were tuned on `fresh_v2`.
2. **Pre-registration cloud deviation (founder-approved):** [CENTERED_FP8_PREREGISTRATION.md](CENTERED_FP8_PREREGISTRATION.md) §§6–7 originally specified RunPod SECURE cloud only. Prior to launch, the founder explicitly approved using RunPod COMMUNITY cloud (`--cloud-type COMMUNITY`, `NVIDIA L40S` @ `$0.79/hr`) for this run while keeping the same zero-account-key-over-SSH and post-download `HF_TOKEN`-deletion controls in `launch_centered_fp8_runpod.py`.
3. **Anchor check update timing:** The initial `L40S` attempt (`m9g4gupobf9gz6`, `2m 56s`, `~$0.04`, terminated) completed Step 0, `BF16` (`2.099109`), and `Log8-center8` (`2.103843`) on `Qwen2.5-7B`, then halted **after** observing Qwen's `BF16`/`Log8-center8` hook NLLs and **before** scoring any `FP8` or `INT8` arm on `fresh_v2`, because the initial pre-run guess (`max_log8_abs_diff = 0.045`) underestimated Qwen's `0.059259`-nat `Block − Hook` gap. After local verification found no hook bug, `verify_gpu_harness_anchors` was updated to check exact `BF16` match (`<= 0.010`), active quantization (`hook_delta >= 0.0005`), and upper bound by exact-integer `Block` (`<= exact + 0.020`), without modifying any quantization code or the §5 decision rule. *(Benign metadata note: the static `evaluation_scope` string in `CENTERED_FP8_CONTROL.json:4` still mentions `0.045`; the actual executed bounds are recorded verbatim in each model's `harness_anchor_check` object.)*
4. **GSM8K not yet run:** Phase 1 ran `--skip-gsm8k` to protect the primary endpoint. Centered `FP8-E4M3` downstream math accuracy on `gsm8k_300_v2` remains **unmeasured** (per [CENTERED_FP8_PREREGISTRATION.md](CENTERED_FP8_PREREGISTRATION.md) §6, prior H100 `B=16` timings put all 8 arms across both models at `~62 min` plus the 16-problem parity gate).
5. **Prior-art note on softmax key centering:** Exploiting softmax shift invariance to remove fixed/mean key offsets (especially `Qwen2.5`'s `k_proj.bias`) is established prior art in KV-cache storage quantization — see Shah & Kukkala (*"Local Affine Quantization for KV Caches"*, `arXiv:2612.03029`), FlagRot (`arXiv:2611.03992`), OptR (`arXiv:2608.02691`), and NOVA-KV (`arXiv:2608.04074`). Our `center8` construction should therefore be framed as applying a known softmax invariance (specifically calibration-free `k[0]` subtraction inside the 8-bit `Q·K` compute path), not as discovering key centering.
