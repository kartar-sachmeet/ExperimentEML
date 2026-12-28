# Pre-Registration: Direction A — Exact-Integer `Block` Accuracy Gap Ablation & Confirmation (`Qwen2.5-7B` & `Llama-3.1-8B`)

- **Date:** 26 December 2026 (Locked prior to any GPU rental or `fresh_v3` scoring; updated with all 9 pre-GPU audit fixes from `t140`)
- **Status:** `PREREGISTERED_AWAITING_APPROVAL` (`$0` spent; `fresh_v3.jsonl` frozen & SHA-256 hashed **before** Phase 1; GPU execution gated on explicit founder approval)
- **Runner & Launcher:** [run_block_gap_ablation.py](../../experiments/log8_7b_heldout/run_block_gap_ablation.py) · [launch_block_gap_runpod.py](../../experiments/log8_7b_heldout/launch_block_gap_runpod.py) · **Unit, Cache & Bundle Tests:** [test_block_gap_ablation.py](../../tests/test_block_gap_ablation.py)
- **Frozen Confirmation Split (`fresh_v3.jsonl`):** SHA-256 `34304e61f8be810703d1ef3ce77efd754b3256db1e2c3cad6b3536d9040e9b5a` ([manifest_v3.json](../../experiments/log8_7b_heldout/corpus/manifest_v3.json), `96` docs = `48` wiki / `24` math / `24` code, verified `0` whitespace-token 13-grams against all 6 prior splits; *disclosure per `t140` audit: under `\w+` tokenization, 2 code docs share 1 and 5 13-grams of `unittest` skip boilerplate with `fresh_v2`'s `test_compositional_verifier.py` — file left frozen as hashed*).
- **Related Records:** [CENTERED_FP8_CONTROL.md](CENTERED_FP8_CONTROL.md) · [LOG8_7B_GAPS_RESOLUTION.md](LOG8_7B_GAPS_RESOLUTION.md) · [LOG8_7B_BASELINES_AND_FRESH_EVAL.md](LOG8_7B_BASELINES_AND_FRESH_EVAL.md) · [r1_full_block_log8.py](../../experiments/eml_lm_scaling/r1_full_block_log8.py)

---

## 1. Scientific Question & Motivation

In [CENTERED_FP8_CONTROL.md](CENTERED_FP8_CONTROL.md), we uncovered a large gap on `Qwen2.5-7B` (`fresh_v2`, 96 docs):
- **Simulated floating-point hooks** (`uniform_quant_hooks`, quantizing decoder `nn.Linear` + centered post-RoPE `Q, K, V` with BF16 norms/SwiGLU/`lm_head` and FP32 softmax): `Log8-center8` is **`+0.004734` nats** over `BF16` (`2.103843` vs `2.099109`), and `SmoothLog8-center8 (α=0.5)` is **`+0.000463` nats** (`2.099572`).
- **Exact-integer hardware `Block("center8")`** ([r1_full_block_log8.py](../../experiments/eml_lm_scaling/r1_full_block_log8.py)): `Qwen2.5-7B` sits at **`+0.064106` nats** (`2.163102` vs `2.098996`) — **`0.059259` nats worse** than simulated hooks.
- **Negative control (`Llama-3.1-8B`):** Exact-integer `Block("center8")` (`+0.020675`, `2.137884`) is only **`0.002944` nats** above simulated hooks (`+0.017042`, `2.134940`).

**Prior evidence sharpening our hypothesis:** In [LOG8_7B_BASELINES_AND_FRESH_EVAL.json](LOG8_7B_BASELINES_AND_FRESH_EVAL.json), offline `SmoothQuant (α=0.5)` (`qat_log8.smooth_channels`) — which ONLY rescales `(input_layernorm → q/k/v)`, `(post_attention_layernorm → gate/up)`, and `(up → down)` and **never touches `final_norm`, `lm_head`, or softmax `P`** — cut exact-integer `Block("center8")` on `Qwen2.5-7B` from `+0.0527 → +0.0205` (`heldout_96`) and `+0.0785 → +0.0202` (`fresh_48`). That is strong evidence (not a strict additive bound, since components can interact) that `Block.norm` and/or `SwiGLU → down` dominate the unsmoothed gap rather than `lm_head`.

**Core Question:** Which exact integer component(s) of `r1_full_block_log8.Block` cause Qwen's unsmoothed `~0.06` gap AND the remaining `~0.02` gap after `SmoothQuant (α=0.5)` — and does a buildable integer hardware change recover `>= 50%` of its regime gap so exact-integer `Block` clears `< +0.020` nats (95% CI upper bound) on **both** models on untouched `fresh_v3`?

---

## 2. The 6 Exact-Integer vs Float-Hook Components (`AblatedBlock`)

`AblatedBlock` subclasses `r1_full_block_log8.Block` with 6 independent component toggles through **one general forward path (no pure-center8 shortcut)**:

| Component Flag | Exact-Integer Default (`Block`) | Buildable Hardware Candidate | Diagnostic Float Locator |
|---|---|---|---|
| `norm_mode` | `int_3round` (`encode(x) + encode(gamma) → codes`) | **`int_wide_1round`** (existing `Block` `"wide"` Q18 `log(x)+log(g)-rms → codes`, `0` extra bytes) | `float` (BF16 `RMSNorm`) |
| `swiglu_mode` | `int` (integer log-space `silu(gate)*up → codes`) | — *(none yet)* | `float` (`F.silu(gate)*up`) |
| `lm_head_mode` | `int` (integer `final_norm` + Log8 `lm_head`) | — *(none yet)* | `float` (BF16 `model.norm` + `lm_head`) |
| `attn_p_mode` | `int` (integer log-softmax + Log8 `P*V_scale`) | — *(none yet)* | `float` (Log8 `Q, K_ctr, V`, FP32 `P @ V_q`) |
| `dots_mode` | `int_q14` (exact integer `Q14` LUT `dots` + `drain`) | — *(none yet)* | `float_dequant` (Log8-decoded FP32 `F.linear`) |
| `residual_mode` | `int_q20` (Q20 fixed-point residual + fixed RoPE) | — *(expected null; `c8_res_float` dropped)* | `float` (used in `hooks_equiv`) |

**Verified CPU Unit-Test Invariants ([test_block_gap_ablation.py](../../tests/test_block_gap_ablation.py)):**
1. General `AblatedBlock.forward` with all 6 integer defaults reproduces `s.Block("center8")` **bit-for-bit** (`torch.equal`) on tiny `Qwen2` and tiny `Llama`.
2. With **random non-unit `gamma`** (`norm.weight`), `c8_norm_wide` differs from `center8_exact` and reproduces `s.Block("wide").norm` **bit-for-bit**.
3. Shared `HostWeightCache` is cleared on every base↔smoothed transition (verified: a smoothed arm can never read stale base codes).

---

## 3. Strict Data Hygiene & Power — Disjoint `calibration_v1` Splits & Pre-Frozen `fresh_v3`

`fresh_v2` has already been observed repeatedly and **MUST NOT be used.**

1. **Phase 1 — Diagnosis Splits (100% strictly inside `calibration_v1.jsonl`, `128` docs = `64` wiki / `48` math / `16` code):**
   - **`cal_fit` (even indices `cal[0::2]`, `64` docs = `32` wiki / `24` math / `8` code):** used **exclusively** to fit `SmoothQuant (α = 0.5)` diagonal channel scales. Never scored in Phase 1.
   - **`cal_eval_32` (`cal[1::4]`, `32` docs = `16` wiki / `12` math / `4` code; exact 4:3:1 domain ratio, 0% overlap with `cal_fit`):** scores unsmoothed arms (where Qwen's `~0.06` gap has high SNR).
   - **`cal_eval_64` (ALL `64` odd docs `cal[1::2]`, `32` wiki / `24` math / `8` code; 0% overlap with `cal_fit`, `cal_eval_32 == cal_eval_64[0::2]`):** scores `BF16` and ALL smoothed arms (`smooth_*`), shrinking the 95% CI half-width from `~0.009` to `~0.006` nats to resolve the remaining `~0.02` gap. Any contrast whose 95% CI vs its regime baseline crosses `0` is reported as `UNRESOLVED`.
2. **Phase 2 — One-Shot Confirmation Split (`fresh_v3.jsonl`, `96` docs / `12,288` targets, FROZEN BEFORE PHASE 1):**
   - Built by [freeze_fresh_v3.py](../../experiments/log8_7b_heldout/freeze_fresh_v3.py), SHA-256 `34304e61f8be810703d1ef3ce77efd754b3256db1e2c3cad6b3536d9040e9b5a`, verified `0` 13-gram overlap with `calibration_v1`, `heldout_v1`, `fresh_untouched_48`, `old_gsm8k_50`, `fresh_v2`, and `gsm8k_300_v2`.

---

## 4. Phase 1 Bidirectional Ablation Matrix (Grouped by Weight State for Shared Cache)

- **`Qwen2.5-7B` Base (`α = 0.0`, `cal_eval_32`):** `BF16` (`cal_eval_64`), `center8_exact`, `c8_norm_wide` *(buildable)*, `c8_norm_float`, `c8_swiglu_float`, `c8_lm_head_float`, `c8_attn_p_float`, `c8_dots_float`; plus reverse add-one-in `hooks_equiv`, `add_norm_int`, `add_swiglu_int`, `add_lm_head_int`, `add_attn_p_int`, `add_dots_int`. *(Dropped `c8_res_float` as expected null.)*
- **`Qwen2.5-7B` Smoothed (`α = 0.5` fit strictly on `cal_fit`, ALL 64 odd docs `cal_eval_64`):** `smooth_center8_exact`, `smooth_c8_norm_wide` *(buildable)*, `smooth_c8_norm_float`, `smooth_c8_swiglu_float`, `smooth_c8_lm_head_float`, `smooth_c8_attn_p_float`, `smooth_c8_dots_float`, `smooth_hooks_equiv` *(smoothed float floor)*.
- **`Llama-3.1-8B` Negative Control (`cal_eval_32`):** `BF16` (`cal_eval_64`), `center8_exact`, `c8_norm_wide` *(buildable)*, `c8_norm_float`, `c8_lm_head_float`, `hooks_equiv`.

---

## 5. Pre-Registered Pass / Stop Criteria (Locked Before Any GPU Spend)

1. **Phase 1 Diagnosis Gate (strictly separated by regime AND buildable vs diagnostic):**
   - **Unsmoothed regime (`cal_eval_32`):** Judge ONLY `c8_*` arms against `center8_exact − hooks_equiv`. (`smooth_*` arms NEVER count toward the unsmoothed gate.)
   - **Smoothed regime (`cal_eval_64`):** Judge ONLY `smooth_c8_*` arms against `smooth_center8_exact − smooth_hooks_equiv`.
   - **Explicit decision outcomes (diagnostic `*_float` arms locate the loss; they are NOT zero-multiplier fixes):**
     - **`PHASE2_CONFIRM_BUILDABLE_FIX`:** A buildable integer candidate (`c8_norm_wide` or `smooth_c8_norm_wide`) recovers `>= 50%` of its regime's gap with 95% CI strictly `< 0` vs its baseline → freeze and confirm once on `fresh_v3`.
     - **`DESIGN_INTEGER_FIX_BEFORE_PHASE2`:** A diagnostic `*_float` locator recovers `>= 50%` of its regime's gap, but no currently buildable candidate does → Phase 1 ends with designing a concrete integer hardware fix (with stated byte/cycle cost) before any Phase 2 GPU run.
     - **`STOP_NO_50PCT_LOCATOR`:** No locator recovers `>= 50%` → STOP.
2. **Phase 2 Confirmation Gate (one-shot on frozen `fresh_v3`, 96 docs per model — separate approval after Phase 1):**
   - **PASS:** 10,000-resample paired bootstrap upper 95% CI of `NLL(fix) − NLL(BF16)` is `< +0.020` nats/token on **BOTH** `Qwen2.5-7B` and `Llama-3.1-8B`, with zero training and stated hardware byte/cycle cost.

---

## 6. Launcher, Remaining-Arms Timing Guard & Live Phase 1 Cost Quote

- **Audited Launcher:** [launch_block_gap_runpod.py](../../experiments/log8_7b_heldout/launch_block_gap_runpod.py) reuses [launch_centered_fp8_runpod.py](../../experiments/log8_7b_heldout/launch_centered_fp8_runpod.py)'s exact protections: dry-run default (`--confirm-spend` required), zero transmission of account `RUNPOD_API_KEY` over SSH (verified by canary test), pod-scoped self-terminate watchdog selftest, transient `HF_TOKEN` deleted immediately after `--download-only` before offline eval, 2-second `CUDA_OK` preflight, minimal verified upload bundle (`43` files, `< 5 MB`), and guaranteed termination in `finally:`.
- **Shared `HostWeightCache` Speedup & Steady-State Remaining-Arms Timing Guard:** Sharing one cache per weight state encodes 7B/8B weights only twice on Qwen (base + smoothed) and once on Llama (saving `~15–18 min` of repeated CPU encoding). Exact weighted integer-arm count is **`23`** (`7` base + `6×2 = 12` smoothed on Qwen = `19`, plus `4` base on Llama). Both the batch-2 guard and the post-`center8_exact` guard project from **steady batches (`2` onward)** plus one measured encode overhead per remaining weight state (`2` after Qwen base, `0` after Llama base), halting cleanly (exit code 3) if projected total exceeds `0.85 * max_runtime_seconds`.
- **Updated Phase 1 Cost Quote (Post-A40 Micro-Probe, 26 Dec 2026 — Awaiting Direct Founder Approval):**
  - **Exact Launch Settings:** `--cloud-type SECURE --gpu-id "NVIDIA A40" --max-hourly-usd 0.65 --max-runtime-seconds 7200`
  - **Hard Cap:** **`2.0 hr` (`7,200 s`) at `$0.59/hr` live (`<= $0.65/hr` cap) = `$1.18` at live price (`$1.30` worst-case cap)** (`max_projected_seconds = 6,120 s = 102 min`, vs `~72–78 min` realistic runner time for all `23` weighted arms + 3 weight encodings + float/BF16 arms + model load). If the GPU run hits any error, stop, tear down, and report before any relaunch.

---

## 7. Execution Log & Pre-Relaunch Micro-Probe Deviation (26 Dec 2026)

1. **Halted Attempt 1 (26 Dec 2026 — SECURE `NVIDIA A40`, pod `e71164oe2c9unn`, `~41 min`, `~$0.40`, verified terminated with `0` active pods):**
   - **Cloud/GPU deviation:** COMMUNITY `NVIDIA L40S` went out of stock (`stock = None`) immediately before launch; the founder approved SECURE `NVIDIA A40` (`$0.59/hr`, `1.5 hr` / `$0.89` cap).
   - **What ran:** Preflight (`CUDA_OK`), pod-scoped watchdog, pinned downloads, and `Qwen2.5-7B` `BF16` on `cal_eval_64` (`8.76 s`, `mean_nll = 1.587548`). **Zero integer arms finished** (Arm #1 `center8_exact` ran 40 min at 100% GPU before manual halt & verified teardown). `fresh_v3.jsonl` remains completely untouched and §5 decision rules are **unchanged**.
   - **Root cause (strongly supported by measurement):** `run_block_gap_ablation.py` called `backend.device_backend(dev)` without `compile=True` (unlike `run_7b_gpu.sh` and `run_gaps_gpu.py`, which passed `compile=(device != "cpu")`).
2. **Completed 10-Minute Dot-Kernel Micro-Probe (`--probe-dots`, 26 Dec 2026 — SECURE `NVIDIA A40`, pod `sbgszfxy9shweu`, `57 s`, `~$0.01`, `0` active pods):**
   - Saved in [EXACT_BLOCK_DOTS_PROBE.json](EXACT_BLOCK_DOTS_PROBE.json): bit-exact `torch.equal` parity (`eager == C++ == compiled: true/true/true`), eager projected `2,630–2,643 s` (~44 min) per 32-doc arm (matching Attempt 1's 40-min stall), compiled Triton hit **`20.7×–22.7×` speedup** (`115.8–127.7 s` dot-only; `166.0 s` / `2.77 min` with `+30%` overhead margin).
3. **Post-Probe Audit Fixes (`$0`, CPU-verified per `t140` review):**
   - Derived `BatchHardTimeout` from `BaseException` (cannot be swallowed by `backend.TorchDots`'s `except Exception`), replaced silent CUDA eager fallback with `StrictCompiledTorchDots` raising `CudaCompileFallbackError` immediately (keeping the launcher timeout and pod-scoped watchdog as the true external backstops since Python `SIGALRM` runs between bytecodes).
   - Corrected total weighted exact-integer arm count to **`23`** (`19` Qwen + `4` Llama), projected both batch-2 and arm-1 guards from steady batches (`2+`) plus one encode overhead per remaining weight state (`2` after Qwen base, `0` after Llama base), and raised the Phase 1 hard cap to **`2.0 h` (`7,200 s`)** on SECURE `NVIDIA A40` (`$0.59/hr` → **`$1.18`** at live price, `$1.30` worst-case cap at `$0.65/hr`).
