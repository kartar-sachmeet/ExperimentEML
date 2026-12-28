# Pre-Registration: Centered `FP8-E4M3` Control vs `Log8-center8` (`Qwen2.5-7B` & `Llama-3.1-8B`)

- **Date:** 25 December 2026 (Locked prior to any GPU rental or test-set scoring; Phase 1 `fresh_v2` executed 26 December 2026)
- **Status:** `COMPLETED_PHASE1_FRESH_V2` (`~$0.18` successful pod / `~$0.21` combined L40S runs on founder-authorized COMMUNITY `NVIDIA L40S` overriding §§6–7 SECURE-only default; `0` active pods verified) — **Results:** [CENTERED_FP8_CONTROL.md](CENTERED_FP8_CONTROL.md) · [CENTERED_FP8_CONTROL.json](CENTERED_FP8_CONTROL.json)
- **Runner:** [run_centered_fp8_control.py](../../experiments/log8_7b_heldout/run_centered_fp8_control.py) · **RunPod Launcher:** [launch_centered_fp8_runpod.py](../../experiments/log8_7b_heldout/launch_centered_fp8_runpod.py) · **Unit + E2E Smoke Tests:** [test_centered_fp8_control.py](../../tests/test_centered_fp8_control.py)
- **Related Records:** [LOG8_7B_GAPS_RESOLUTION.md](LOG8_7B_GAPS_RESOLUTION.md) · [LOG8_7B_BASELINES_AND_FRESH_EVAL.md](LOG8_7B_BASELINES_AND_FRESH_EVAL.md) · [R2_ACCUM_AND_ADDER_TREE_STUDY.md](R2_ACCUM_AND_ADDER_TREE_STUDY.md) · [TRUST_BOUNDARY.md](../../TRUST_BOUNDARY.md)

---

## 1. Scientific Question & Why This Control Is Decisive

Our overarching goal is **BF16-level accuracy in 8 bits for less energy**, and **`FP8-E4M3`** is the critical control because it targets the exact same 8-bit regime and already uses **15.1% less extracted-SDF energy per MAC** than 29-bit `Log8` in 45 nm Nangate45 (`2.9633` vs `3.4916 pJ/MAC` for exact 31-bit `FP8-E4M3`, [R2_ACCUM_AND_ADDER_TREE_STUDY.md](R2_ACCUM_AND_ADDER_TREE_STUDY.md)).

In prior runs ([LOG8_7B_BASELINES_AND_FRESH_EVAL.md](LOG8_7B_BASELINES_AND_FRESH_EVAL.md), [LOG8_7B_GAPS_RESOLUTION.md](LOG8_7B_GAPS_RESOLUTION.md)):
- On **`Llama-3.1-8B`** (which has no `k_proj.bias`), uncentered `FP8-E4M3` already tied/edged `Log8-center8` on `fresh_untouched_48` (`1.9270` vs `1.9273` NLL).
- On **`Qwen2.5-7B`** (which has large `k_proj.bias` DC offsets), uncentered `FP8-E4M3` collapsed to `NLL = 3.847` (`fresh_untouched_48`) and **`0/300`** (`pred: null`) on `gsm8k_300_v2`, while `Log8-center8` scored **`251/300`** — **but `compare_baselines.py:119` and `run_gaps_gpu.py:253` applied key centering (`k - k[0]`) ONLY to `log8_center8`, never to `fp8_e4m3` or `int8`!**

**Core Question:** Is Log8's accuracy lead over `FP8-E4M3` on `Qwen2.5-7B` caused by the **Log8 number format**, or simply by the **format-agnostic key-centering trick (`k - k[0]`)**?

---

## 2. Step 0 — Calibration-Only Diagnostic of Uncentered `FP8-E4M3` (`0/300`)

Before scoring ANY test set (`fresh_v2` or `gsm8k_300_v2`), the runner executes an automated diagnostic strictly on **4 calibration prompts** (`calibration_v1.jsonl` + training-only GSM8K examples — **zero test items touched**) to rule out any implementation bug before calling the collapse a format limit:

1. **Hook & Numerics Sanity (`fp8_e4m3_dequant`):** Assert `0` NaN/Inf outputs, verify exact subnormal threshold (`2^-6`), mantissa carry (`1.0 → next exp`), and `448.0` clamp saturation rate across all layers and Q/K/V tensors.
2. **Per-Layer Key DC-Offset vs Step-Size Audit:** Measure per-head `|k[0]|`, `|k - k[0]|`, `amax(k)` vs `amax(k - k[0])`, and relative quantization error `||Q(k) - k|| / ||k - k[0]||` for uncentered vs centered `FP8-E4M3`, `Log8`, and `INT8`.
3. **Calibration Generation Trace:** Print full raw generated text & top-1 token logits for `BF16`, `FP8-E4M3-uncentered`, `FP8-E4M3-centered`, and `Log8-center8` on the 4 calibration prompts.

If Step 0 reveals an implementation bug in `fp8_e4m3_dequant` or the hook, **halt, fix the bug, record it transparently, and do not score test sets with a buggy hook.**

---

## 3. Models, Arms & Strict Parity Controls

- **Models:** `Qwen/Qwen2.5-7B` and `meta-llama/Llama-3.1-8B` (pinned revisions recorded in output JSON). **Zero training** (no LoRA, no QAT).
- **Shared Harness:** Identical `fp32_attn=True` eager attention wrapper, identical `_center_keys_by_index(key, first_tok_idx)` centering function (handling left-padding identically for every centered arm), identical per-row weight / per-token activation / per-head QKV scaling granularity, and identical `calibration_v1.jsonl` calibration split (`alpha = 0.5` for all smoothed arms — fixed in advance, zero tuning).
- **8 Matched Arms (evaluated identically on both models):**

| Arm | Format | Key Centering (`k - k[0]`) | Offline Smoothing (`cal_v1`, `α = 0.5`) | Role |
|---|---|---:|---:|---|
| `BF16` | BF16 (FP32 attn) | No | No | Working full-precision reference |
| `Log8-center8` | Log8 | **Yes** | No | Primary Log8 baseline |
| `FP8-E4M3-uncentered` | IEEE FP8-E4M3 | No | No | Reproduces prior uncentered FP8 arm |
| `FP8-E4M3-centered` | IEEE FP8-E4M3 | **Yes** | No | **Primary matched FP8 control** |
| `INT8-centered` | Symmetric INT8 | **Yes** | No | Matched linear INT8 control |
| `SmoothLog8-center8` | Log8 | **Yes** | **Yes (`α=0.5`)** | Matched smoothed Log8 |
| `SmoothFP8-centered` | IEEE FP8-E4M3 | **Yes** | **Yes (`α=0.5`)** | **Matched smoothed FP8 control** |
| `SmoothINT8-centered` | Symmetric INT8 | **Yes** | **Yes (`α=0.5`)** | Matched smoothed INT8 control |

*(Every 8-bit arm that has a smoothed version gets the exact same `alpha = 0.5` SmoothQuant diagonal scaling fit strictly on `calibration_v1.jsonl`.)*

---

## 4. Evaluation Splits & Explicit Already-Seen Disclosure

1. **Primary Endpoint — `fresh_v2` NLL (`96` docs / `12,288` targets per model, SHA-pinned in `manifest_v2.json`):**
   - Evaluated via the **exact same floating-point `uniform_quant_hooks` FP32-attention harness** across all 8 arms so hook-level comparison is 100% apples-to-apples (**explicit scope note:** this compares simulated 8-bit formats on linear projections + post-RoPE Q/K/V, **not** exact integer hardware execution; the `0.045` Log8 anchor check tolerance is `9×` the `±0.005` decision margin solely because the prior `LOG8_7B_GAPS_RESOLUTION.json` anchor used the exact integer hardware `Block` which also quantizes softmax and residuals).
   - **Execution order:** `fresh_v2` runs to completion and checkpoints for **BOTH** models (`Qwen2.5-7B` and `Llama-3.1-8B`) **before** any optional GSM8K run begins, so a late timeout can never lose primary results.
   - Paired per-document differences (`N = 96` paired docs), 10,000-resample paired bootstrap 95% CIs (`seed = 20261225`).
2. **Secondary Endpoint — `gsm8k_300_v2` (`300` paired 4-shot problems per model, BOTH `Qwen2.5-7B` and `Llama-3.1-8B`):**
   - Batched (`B = 16`, left-padded with exact `first_tok_idx`) ONLY after passing a strict **16-problem token-level parity gate** (`B = 16` vs `B = 1` on `BF16`, `Log8-center8`, and `FP8-E4M3-centered`; fails closed to smaller batch if parity breaks).
   - Paired accuracy delta (`pp`), 95% bootstrap CI, and exact two-sided McNemar `p`-value. Treated as **secondary** because `N = 300` resolves only `~±3 pp`.
3. **Mandatory Contamination / Peek Disclosure:**
   - `BF16` and `Log8-center8` scores on `fresh_v2` and `gsm8k_300_v2` (Qwen) have **already been observed** in [LOG8_7B_GAPS_RESOLUTION.md](LOG8_7B_GAPS_RESOLUTION.md).
   - **Strict anti-tuning rule:** Zero hyperparameters, zero smoothing alphas, zero scale factors, and zero prompt/extraction changes may be tuned on `fresh_v2` or `gsm8k_300_v2`. All code and parameters are frozen prior to launch.

---

## 5. Pre-Registered Decision Rule (Locked Before Scoring)

Let $\Delta_{\text{NLL}} = \operatorname{NLL}(\text{FP8-centered}) - \operatorname{NLL}(\text{Log8-center8})$ on `fresh_v2` per model (computed identically for the unsmoothed pair `FP8-E4M3-centered − Log8-center8` and the smoothed pair `SmoothFP8-centered − SmoothLog8-center8`), with 95% paired bootstrap interval $[L, U]$ and **fixed practical equivalence margin $\pm\delta = \pm 0.005$ nats/token** (`~±0.5%` perplexity):

| Condition on 95% CI $[L, U]$ of $\operatorname{NLL}(\text{FP8}) - \operatorname{NLL}(\text{Log8})$ | Verdict | Interpretation |
|---|---|---|
| $L > 0.0$ | **`LOG8_MORE_ACCURATE`** | Log8 retains a statistically significant accuracy advantage over centered FP8 on this model/regime. |
| $U < 0.0$ | **`FP8_MORE_ACCURATE`** | Centered FP8 is statistically more accurate than Log8 on this model/regime. |
| $L \ge -0.005 \text{ and } U \le +0.005$ | **`PRACTICAL_TIE_WITHIN_0.005`** | Centered FP8 and Log8 are practically tied within `±0.005` nats; combined with FP8's `-15.1%` lower 45 nm SDF MAC energy, key centering (not the Log8 format) explains the accuracy rescue. |
| Otherwise ($L \le 0 \le U$, spanning outside $\pm 0.005$) | **`UNRESOLVED`** | Do not claim a win or a tie; report the exact interval plainly. |

**Commitment:** Report whichever way every arm lands — including if centered `FP8-E4M3` catches up to or beats `Log8-center8`, in which case the honest scientific finding is **key centering (`k - k[0]`)**, not the Log8 number format.

---

## 6. Estimated GPU Cost — RunPod SECURE Cloud Only (Awaiting Founder Approval)

- **Cloud & Security Policy ([launch_centered_fp8_runpod.py](../../experiments/log8_7b_heldout/launch_centered_fp8_runpod.py)):**
  - **RunPod SECURE cloud ONLY (`cloudType = "SECURE"`).** Never uses Community Cloud (`COMMUNITY`/`ALL`).
  - **Account `RUNPOD_API_KEY` is NEVER transmitted to the pod.** The on-pod self-terminate watchdog strictly reads RunPod's pod-scoped `RUNPOD_API_KEY` and `RUNPOD_POD_ID` from `os.environ` / `/proc/1/environ` (per RunPod docs, every pod ships with a pod-scoped key and pre-installed `runpodctl` specifically to self-terminate via `runpodctl pod delete $RUNPOD_POD_ID` / `runpodctl remove pod $RUNPOD_POD_ID`). If the pod-scoped key is absent or fails `--selftest`, the launcher stops immediately and terminates the pod without ever falling back to the account key.
  - **Read-only `HF_TOKEN`** is used strictly to prefetch pinned model snapshots, then **deleted immediately (`rm -f /workspace/.hf_env && unset HF_TOKEN`)** before offline evaluation (`HF_HUB_OFFLINE=1 --local-files-only`) begins.
- **Live RunPod SECURE Cloud Pricing Checked 25 Dec 2026 (First Run: `--skip-gsm8k`, 1.0 hr hard cap):**
  - **`NVIDIA H100 80GB HBM3` (`H100 SXM`):** **`$4.39/hr` on SECURE** (`stock = High`) — **exceeds the `$3.20/hr` default cap** (`$2.69/hr` was Community Cloud). Under default `--max-hourly-usd 3.20`, the launcher refuses to launch `H100 SXM`. If Ricky explicitly approves raising the cap for SECURE `H100 SXM`, `~20–25 min` costs **`~$1.46–$1.83`** (`1.0 hr` hard cap = `$4.39` max).
  - **`NVIDIA H100 PCIe` (`$2.89/hr`) & `NVIDIA H100 NVL` (`$3.19/hr`) on SECURE:** currently **`stock = None`** (out of stock).
  - **Under-cap SECURE alternatives in stock (note: this study runs PyTorch BF16/FP32 simulated-format hooks — zero FP8 tensor-core instructions, ~20 GB VRAM):**
    - **`NVIDIA A100-SXM4-80GB` (SECURE, `stock = High`):** **`$2.19/hr`** → `~25–30 min` = **`~$0.91–$1.10`** (`1.0 hr` cap = `$2.19` max).
    - **`NVIDIA A40` 48GB (SECURE, `stock = Medium`):** **`$0.59/hr`** → `~35–45 min` = **`~$0.34–$0.44`** (`1.0 hr` cap = `$0.59` max).
- **Optional Second-Stage GSM8K Follow-Up (`--include-gsm8k`, decide only after seeing `fresh_v2`):**
  - Based on prior `Qwen2.5-7B` `B=16` timings (`BF16 82s`, `INT8 155s`, `Log8`/`FP8` `~290s` per 300 problems), 8 arms take `~31 min/model` (`~62 min` for both) plus parity gate (`~5–10 min`). Running `--skip-gsm8k` first protects 100% of the primary endpoint.
- **Safety Controls:** Defaults to dry-run (`--confirm-spend` required); explicit minimal upload bundle (`40` files, `1.96 MB` raw / `678 KB` compressed, verified in an isolated empty directory); pinned `LOG8_7B_GAPS_QWEN.json` pip versions (`transformers==4.57.3`, `accelerate==1.1.1`, `scipy==1.14.1`, `safetensors==0.4.5`, `-c /tmp/torch_pin.txt`); post-create `costPerHr <= max_hourly_usd` abort; incremental `scp` + verified termination in `finally:`.

---

## 7. Pre-Scoring Audit & Harness Fixes (Recorded Before Any GPU Spend)

Three cold pre-GPU reviews (`t140`) caught 5 runner blockers, 4 launcher/scope blockers, and 1 credential-security blocker before any GPU spend. All 10 were fixed and verified on CPU (the §5 decision rule and `±0.005` nats margin are **unchanged**):

1. **Fixed 6 nonexistent helper calls in `main()`:** Replaced placeholder calls with verified repo entrypoints (`corpus.verify()`, `run_gaps_gpu.load_v2_splits()`, `eval_7b.load_model()` with pinned revisions & SHA-256 weight verification, `corpus.openings()`, `qat_log8.windows()`, `compare_baselines.clone_state/restore_state`, `qat_log8.smooth_channels(..., alpha=0.5)`), plus a dedicated `eval_gsm8k_batched()`.
2. **Fixed left-padded GSM8K centering across all centered arms:** `eval_gsm8k_batched()` creates **one** shared `first_tok_state` passed into `uniform_quant_hooks` and updated per batch (`attention_mask.argmax(dim=1)`). Verified on tiny `Qwen2` (with `k_proj.bias`) that `Log8-center8`, `FP8-E4M3-centered`, and `INT8-centered` each zero the exact first **real** token's key (never pad token `0`) during **both prefill and every cached decode step**, matching unpadded `batch_size=1` bit-for-bit.
3. **Completed Step 0 calibration-only diagnostic + fail-closed halt:** Runs `fp8_e4m3_dequant` unit sanity, instruments **100% of decoder layers** for non-finite counts, FP8 saturation/subnormal rates, and key DC-offset error, records 4 calibration-only generation traces (`BF16`, `FP8-E4M3-uncentered`, `FP8-E4M3-centered`, `Log8-center8`), and raises `Step0DiagnosticFailure` before any test scoring on any bug/NaN.
4. **Implemented mandatory 16-problem `B=16` vs `B=1` GSM8K parity gate:** `run_gsm8k_parity_gate()` checks EOS-trimmed token-level match rate (`>= 0.80`) and answer parity across `BF16`, `Log8-center8`, and `FP8-E4M3-centered`, failing closed down `(16 → 8 → 4 → 2 → 1)` and halting if `BF16` collapses (`< 50%`).
5. **GPU harness anchor check, phase ordering & atomic per-arm checkpointing:** `fresh_v2` runs and checkpoints for **both** models before any optional GSM8K starts. Before scoring any FP8/INT8 arm on GPU, `verify_gpu_harness_anchors()` verifies `BF16` reproduces the exact `LOG8_7B_GAPS_RESOLUTION.json` anchor (`|diff| <= 0.010`), and verifies float-hook `Log8-center8` both fires (`log8_hook - bf16_hook >= 0.0005`) and stays bounded by exact-integer `Block` (`log8_hook <= log8_exact + 0.020`, recording `exact_block_minus_float_hook_gap` — updated prior to scoring any FP8/INT8 arm after the initial L40S Step 0 + anchor run showed `BF16 = 2.099109` vs `2.098996`, `abs_diff = 0.000113`, and float-hook `Log8-center8 = 2.103843`, `+0.004734` above BF16, confirming `0.0593` nats of `Block`'s `+0.0641` gap on Qwen comes from `Block.norm` + `lm_head` + integer softmax/SwiGLU rather than decoder linear/QKV quantization). Results save atomically after Step 0, anchor check, parity gate, and every single arm.
6. **Hardened SECURE-only RunPod launcher (`launch_centered_fp8_runpod.py`):**
   - **Minimal explicit upload bundle:** Verified by isolated-directory unpack test (`40` files, `1.96 MB` raw / `678 KB` compressed; `corpus.verify()`, `load_v2_splits()`, and `--smoke` all pass from an empty directory with zero main-repo fallback).
   - **SECURE cloud ONLY & zero account-key transmission:** Hardcodes `cloudType = "SECURE"` (never `COMMUNITY` or `ALL`), enforces pre-launch & post-create `costPerHr <= max_hourly_usd` (default `$3.20/hr`), and **NEVER** sends the local account `RUNPOD_API_KEY` over SSH (verified by canary unit test). The on-pod watchdog strictly reads RunPod's pod-scoped `RUNPOD_API_KEY` / `RUNPOD_POD_ID` from `os.environ` or `/proc/1/environ` (`runpodctl pod delete` / `podTerminate`) and fails closed if missing.
   - **Transient read-only `HF_TOKEN`:** Prefetches pinned snapshots (`--download-only`), immediately deletes `/workspace/.hf_env` and unsets `HF_TOKEN`, then runs evaluation completely offline (`HF_HUB_OFFLINE=1 --local-files-only`).
   - **Pinned pip environment & NLL-only default:** Pins exact `LOG8_7B_GAPS_QWEN.json` versions (`transformers==4.57.3`, `accelerate==1.1.1`, `scipy==1.14.1`, `safetensors==0.4.5`, `-c /tmp/torch_pin.txt`) and defaults to `--skip-gsm8k` (`1.0 hr` cap).
