# Pre-Registration: `Llama-3.1-8B` Weight-vs-Activation `Log8` Loss Diagnosis

- **Date:** 26 December 2026 (Locked prior to any GPU spend; `fresh_v3.jsonl` remains **100% untouched**)
- **Status:** `COMPLETED_VERDICT_ACTIVATIONS_DOMINATE` (Attempt 2 completed on SECURE `NVIDIA A40` pod `n9dycvb1zcgd6h`, `5m 23s`, `~$0.053`, `0` active pods; results in [LLAMA_WA_DIAGNOSIS.md](LLAMA_WA_DIAGNOSIS.md) and [LLAMA_WA_DIAGNOSIS.json](LLAMA_WA_DIAGNOSIS.json); `fresh_v3.jsonl` untouched)
- **Runner, Launcher & Unit Tests:** [run_llama_wa_diagnosis.py](../../experiments/log8_7b_heldout/run_llama_wa_diagnosis.py) · [launch_block_gap_runpod.py](../../experiments/log8_7b_heldout/launch_block_gap_runpod.py) (`--phase wa_diag`) · [test_llama_wa_diagnosis.py](../../tests/test_llama_wa_diagnosis.py)
- **Prior Art Disclosure (No Novelty Claim on Learnable Log-Grid Rounding):** **LogART (ICLR 2026)** already publishes learnable rounding for logarithmic formats. If this diagnosis finds that weights dominate and we later build AdaRound/GPTQ-style rounding on the `Log8` grid, it is a known technique applied to our format — **not** a novel discovery — and `FP8-E4M3` will receive the exact same rounding method in any comparison.

---

## 1. Scientific Question & Why Fast Float Hooks Are Sufficient

In [EXACT_BLOCK_GAP_ABLATION.md](EXACT_BLOCK_GAP_ABLATION.md) (Phase 1) and [OPTION_A_LM_HEAD_SMOOTH.md](OPTION_A_LM_HEAD_SMOOTH.md), `Llama-3.1-8B`'s exact-integer `Block("center8")` loss (`+0.01796` on `cal_eval_32`, `+0.01932` on `cal_eval_64`) was essentially equal to (slightly below) its simulated float-hook `hooks_equiv` loss (`+0.02178` on `cal_eval_32`), and offline `lm_head` channel smoothing was unresolved (`-0.00072`).

**Core Question:** Does `Llama-3.1-8B`'s `~+0.02` `Log8` loss come primarily from rounding **weights (`W`)** or **activations (`A`)**? This directly decides whether smarter weight rounding (AdaRound/GPTQ/LogART-style on the `Log8` grid, fit strictly on `cal_fit`) is worth building.

Because `Llama-3.1-8B` has no positive `Block − hooks` gap, we run the fast float-hook path (`WAHookBlock`), reusing Phase 1's exact `hooks_equiv` configuration and existing quantizers (`qat_log8.log8_dequant` and `run_centered_fp8_control.fp8_e4m3_dequant` — **no new quantizer**).

---

## 2. Exact Classification of Operations & Arm Matrix (`cal_eval_64`, ALL `64` Odd Docs)

- **Fixed Classification of Attention `Q/K/V` Products:** Post-RoPE centered attention `Q`, `K − K[0]`, and `V` products (`Q @ K^T` and `P @ V`) belong **strictly to `A` (activations)** — and inside the exploratory site splits, strictly to **`A_attn` (`log8_a_attn`)**. Kept 100% fixed across every arm.
- **Exact Site Definitions:**
  - `W` (primary decoder weight switch = `{"attn", "mlp"}`): all 7 decoder linear weight matrices per layer (`q/k/v/o` = `"attn"`, `gate/up/down` = `"mlp"`).
  - `A` (primary decoder activation switch = `{"attn", "mlp"}`): all 7 decoder linear inputs (`q/k/v/o` inputs + centered post-RoPE `Q, K, V` = `"attn"`, `gate/up/down` inputs = `"mlp"`).
  - `lm_head` is **unquantized** in primary `W+A`, `W_only`, and `A_only` so `W+A` reproduces Phase 1 `hooks_equiv` **bit-for-bit** (`torch.equal`). The two exploratory `lm_head` arms (`log8_a_lm_head` and `log8_w_lm_head`) independently probe `lm_head`'s input activation or weight matrix.
- **Hard Reproduction Gate (Before Scoring Any Other Arm):**
  - `Llama-3.1-8B` runs a dedicated 32-doc anchor pass on `cal_eval_32` (`cal_eval_64[0::2]`, `batch_size=4`, batched identically to Phase 1, with `backend.host_rotary(model)` entered for every arm) and **MUST** reproduce Phase 1's `hooks_equiv` mean (`2.001228125`) **and every per-doc NLL** within `±0.0005` nats; otherwise the runner **halts immediately** with exit code `4` and saves all 32 per-doc diffs.
- **Reporting-Only Numerical Noise-Floor Pass (Not a Gate):**
  - After `BF16` and `log8_wa` finish on natural `cal_eval_64` order, `Llama-3.1-8B` re-scores `BF16` and `log8_wa` once more under an alternate batch grouping (`even_then_odd = [0,2,...,62, 1,3,...,63]`, un-permuted back to original doc order) to directly measure the GPU batch-grouping numerical noise floor (mean diff, SD, SE, 95% CI, max abs diff).

### Complete 17-Arm Evaluation Matrix (`cal_eval_64`, `n = 64` docs)
1. **`Llama-3.1-8B` (`Log8`, centered keys, no smoothing — 10 arms):**
   - Primary (`4`): `BF16` *(both switches OFF)*, `log8_wa` *(W+A)*, `log8_w_only` *(W only)*, `log8_a_only` *(A only)*.
   - Exploratory site splits (`6`, non-decisional): `log8_a_attn`, `log8_a_mlp`, `log8_a_lm_head`, `log8_w_attn`, `log8_w_mlp`, `log8_w_lm_head`.
2. **`Llama-3.1-8B` (`FP8-E4M3`, centered keys, no smoothing — 3 comparison arms):**
   - `fp8_wa`, `fp8_w_only`, `fp8_a_only`.
3. **`Qwen2.5-7B` (`Log8`, centered keys, decoder `α=0.5` + head `α=0.5` fit strictly on `cal_fit` — 4 comparison arms):**
   - `BF16`, `log8_wa`, `log8_w_only`, `log8_a_only`.

---

## 3. Locked Pre-Registered Decision Rule (Primary = `Llama-3.1-8B` `Log8` Decoder-Only on `cal_eval_64`, `n = 64`)

**Verdict Scope:** Because `lm_head` is outside the primary `W+A`, `W_only`, and `A_only` arms (matching Phase 1's `hooks_equiv`), the primary verdict covers the **decoder only**. For transparency (reporting-only, not a gate), the runner also logs each model's FP32-residual/attn `BF16` arm difference against Phase 1 HF `BF16` (`1.997635` on Llama) and Option A's matching smoothed `option_a_bf16_check` (`1.587315` on Qwen), and clears `float_w_cache` on every `arm.fmt` change so only one quantized format is ever cached in GPU VRAM at once (logging `torch.cuda.max_memory_allocated` per arm).

All comparisons report **raw NLL deltas** (`10,000`-resample paired bootstrap 95% CIs) — **never** percentages of the gap, since `W` and `A` effects need not add linearly. Report `W_only − BF16`, `A_only − BF16`, `W_only − A_only`, `(W+A) − W_only`, and `(W+A) − A_only`.

- **`WEIGHTS_DOMINATE`:** `ci95(W_only − BF16)[0] > 0.0` **AND** `ci95(W_only − A_only)[0] > 0.0`.
  - *Next action:* Draft a smarter weight-rounding test (AdaRound/GPTQ/LogART-style, fit strictly on `cal_fit`, giving `FP8-E4M3` the exact same method).
- **`ACTIVATIONS_DOMINATE`:** `ci95(A_only − BF16)[0] > 0.0` **AND** `ci95(A_only − W_only)[0] > 0.0` (equivalently `ci95(W_only − A_only)[1] < 0.0`).
  - *Next action:* Do **not** build weight rounding; explore activation-side fixes instead.
- **`MIXED_OR_UNRESOLVED`:** Anything else → report raw deltas and ask the founder.
- **Exploratory site splits (`6` arms):** Reported as raw deltas only; no headline claim may rest on them.
- **`--smoke`:** Always returns `SMOKE_NON_DECISIONAL`; `n_docs != 64` returns `INCOMPLETE_NON_DECISIONAL`. `fresh_v3` remains **100% locked**.

---

## 4. Single GPU Price & Hard Cap (Anchored to Live A40 `hooks_equiv` Timing)

- **Measured Phase 1 SECURE `NVIDIA A40` float-hook speed:** `8.59 s` per 32-doc arm (`~17 s` per 64-doc arm).
- **Workload:** `17` float-hook arms × `~17 s` (`~4.8 min`) + model prefetch/setup (`~2.0 min`) ≈ **`~7–9 min` expected (`~$0.08–$0.09` at `$0.59/hr`)**.
- **Exact Launch Settings (Awaiting `t140` Audit & Direct Founder Approval):**
  - `--phase wa_diag --cloud-type SECURE --gpu-id "NVIDIA A40" --max-hourly-usd 0.60 --max-runtime-seconds 1800`
  - **Single Hard Cap:** **`0.5 hr` (`1,800 s`) at `<= $0.60/hr` = `$0.295` live / `$0.30` max** (`max_projected_seconds = 1,530 s = 25.5 min`).

---

## 5. Execution Deviation Log (Attempt 1 Halted on Anchor Gate; No Decision Rule Changes)

- **Attempt 1 (`2026-12-26`, SECURE `NVIDIA A40` pod `18zqpz1nnl4r0h`, `$0.59/hr`, wall time `1m 56s`, actual cost `~$0.02`, verified `0` active pods):**
  - **What ran:** `Llama-3.1-8B` `BF16` (`64` docs, `1.997926`, `6.33 s`, peak `15.50 GiB`, `+0.000291` vs Phase 1 HF `BF16`) and `log8_wa` (`64` docs, `2.015645`, `14.19 s`, peak `29.25 GiB`).
  - **Why it halted (exit code `4`):** On the 32 shared docs `cal_eval_64[0::2]`, `log8_wa` gave `1.997537` vs Phase 1 `hooks_equiv` `2.001228125` (mean diff `-0.003691`, SD `0.0121`, SE `0.0021`, range `[-0.0244, +0.0225]`, exceeding the locked `5e-4` anchor tolerance). No `W_only`, `A_only`, `FP8`, or `Qwen` arms ran; **no verdict** was produced; `fresh_v3.jsonl` remains untouched.
  - **Two code differences from Phase 1 identified at `$0` (not yet proven on GPU until relaunched):** (1) `run_llama_wa_diagnosis.py` did not enter `backend.host_rotary(model)` (so RoPE `cos/sin` came from CUDA libm instead of CPU as in Phase 1); (2) Phase 1 batched `cal_eval_32` in fours among themselves (`[0,2,4,6]`, ...), whereas Attempt 1 batched all 64 docs (`[0,1,2,3]`, ...).
  - **Pre-relaunch fixes (`$0`, CPU-tested, unchanged `5e-4` anchor tolerance & unchanged decision rule):**
    1. Enter `backend.host_rotary(model)` for every arm on every model.
    2. Run a dedicated Phase-1-batched 32-doc anchor pass (`cal_eval_64[0::2]`, `batch_size=4`) before scoring any other arm, checking **both** mean diff and max per-doc diff against `5e-4` (saving all 32 per-doc diffs on pass or fail).
    3. Add reporting-only alternate-batch-grouping passes (`even_then_odd`) for Llama `BF16` and `log8_wa` to measure the numerical noise floor (`~26 s` extra, `< $0.005`).
