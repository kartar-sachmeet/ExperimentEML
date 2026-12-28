# Calibration-Only Per-Subblock & Per-Layer `SmoothLog8` Alpha Sweep (Negative Result)

**Date:** 25 December 2026 · **Grade:** `HELDOUT_REAL` · **Hardware:** NVIDIA H100 80GB HBM3 (`eval_7b.py` exact bit-accurate integer `Block`, 96 frozen held-out documents, 12,288 targets, corpus manifest `9ace2507cc915574a13e09c942e0a23206ad69ceaa62b2a398406dbfb83b0c0d`).

**Verdict (plain negative result):** Selecting `SmoothLog8` $\alpha \in \{0.0, 0.2, 0.35, 0.5, 0.65, 0.8\}$ strictly on the frozen calibration split (`calibration_v1.jsonl`, 128 docs) by **local single-projection Log8 reconstruction MSE** (`qat_log8.tune_smooth_channels`, 0 gradient steps, 0 runtime ops) **failed to beat the best fixed global $\alpha$ on either model**. Neither granularity (`subblock` nor `layer`) should be selected from held-out scores.

## Results (Exact Integer `eval_7b.py`, `center8`, `k2 = 0%`, 0 Multipliers)

| Model | Unsmoothed (`α=0.0`, prior) | Fixed `SmoothLog8` (`α=0.5`, prior) | Calibration-Tuned `subblock` | Calibration-Tuned `layer` |
|---|---:|---:|---:|---:|
| **`meta-llama/Llama-3.1-8B`** | **`+0.017718`** `[+0.0128, +0.0228]` | `+0.021820` `[+0.0160, +0.0282]` | `+0.020151` `[+0.0146, +0.0261]`<br>(`29/96` smoothed, `mean α=0.1885`, cal MSE ratio `0.9945`) | `+0.024570` `[+0.0190, +0.0304]`<br>(`9/96` smoothed, `mean α=0.0609`, cal MSE ratio `0.9954`) |
| **`Qwen/Qwen2.5-7B`** | `+0.052741` `[+0.0458, +0.0597]` | **`+0.020471`** `[+0.0143, +0.0267]` | `+0.046435` `[+0.0396, +0.0532]`<br>(`53/84` smoothed, `mean α=0.3940`, cal MSE ratio `0.9901`) | `+0.024358` `[+0.0181, +0.0307]`<br>(`39/84` smoothed, `mean α=0.2750`, cal MSE ratio `0.9941`) |

### Per-Domain Held-Out $\Delta\text{NLL}$ & Chosen Alpha Histograms

- **`Llama-3.1-8B` `subblock`:** wiki `+0.028685`, code `+0.015567`, math `+0.007666` · agreement `11,382 / 12,288` · correct `6,816 / 6,855` · histogram `{0.0: 67, 0.2: 1, 0.35: 2, 0.5: 5, 0.65: 14, 0.8: 7}` ([eval](llama3.1-8b_smooth_subblock_eval.md), [tune JSON](llama3.1-8b_smooth_subblock.json)).
- **`Llama-3.1-8B` `layer`:** wiki `+0.028572`, code `+0.022048`, math `+0.019086` · agreement `11,365 / 12,288` · correct `6,818 / 6,855` · histogram `{0.0: 87, 0.2: 0, 0.35: 3, 0.5: 0, 0.65: 0, 0.8: 6}` ([eval](llama3.1-8b_smooth_layer_eval.md), [tune JSON](llama3.1-8b_smooth_layer.json)).
- **`Qwen2.5-7B` `subblock`:** wiki `+0.046878`, code `+0.038602`, math `+0.053382` · agreement `10,973 / 12,288` · correct `6,965` · histogram `{0.0: 31, 0.2: 1, 0.35: 5, 0.5: 9, 0.65: 25, 0.8: 13}` ([eval](qwen2.5-7b_smooth_subblock_eval.md), [tune JSON](qwen2.5-7b_smooth_subblock.json)).
- **`Qwen2.5-7B` `layer`:** wiki `+0.024569`, code `+0.032745`, math `+0.015549` · agreement `11,063 / 12,288` · correct `6,953` · histogram `{0.0: 45, 0.2: 0, 0.35: 3, 0.5: 15, 0.65: 15, 0.8: 6}` ([eval](qwen2.5-7b_smooth_layer_eval.md), [tune JSON](qwen2.5-7b_smooth_layer.json)).

## Why Local Linear MSE Lost
1. **Weak proxy correlation with end-to-end loss:** Local single-projection MSE changed by `< 1%` (`mse_ratio = 0.9901–0.9954`) on both models, whereas fixed `α = 0.5` reduced Qwen's actual end-to-end NLL by `61%` (`+0.0527 → +0.0205`). SmoothLog8's main effect is suppressing downstream non-linear softmax (`center8`) and SwiGLU outlier cascades, not single-layer linear MSE.
2. **Aggressive `0.65 / 0.8` picks hurt downstream NLL:** Local MSE repeatedly chose `0.65` or `0.8` (`38/84` subblocks on Qwen `subblock`; `2` full layers at `0.8` on Llama `layer`), degrading held-out NLL relative to fixed `0.5` (Qwen) and fixed `0.0` (Llama).
3. **Next pre-registered step (if approved on GPU):** Replace local linear MSE with **end-to-end calibration NLL / KL divergence** on a fresh unseen test split rather than tuning on local projection MSE.
