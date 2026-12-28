# Milestone R3-2: Pre-Registered `$0` Equal-Byte Complex-Linear LM Kill-Test

**Date:** 24 December 2026 · **Spend:** **`$0`** (100% local CPU + compiled OpenMP bit-exact C++ kernel)
**Verdict:** **`STOP_COMPLEX_LM_PATH`** (3 of 5 pre-registered Codex §6 gates **FAILED**; 2 passed)
**Artifacts:** [Machine-readable ledger](R3_COMPLEX_LM_KILLTEST.json) · [Kill-test runner](../../experiments/r3_complex_log8/complex_lm_killtest.py) · [Compiled bit-exact RTL kernel](../../experiments/r3_complex_log8/r3_bitexact_kernel.cpp) · [Regression test](../../tests/test_r3_complex_lm_killtest.py) · [Preceding R3-1b Debate](R3_1B_OPTIMIZATION_AND_APPLICATIONS_DEBATE.md)

---

## 1. Executive Summary

To settle the final high-upside R3 research hypothesis proposed by Codex in [R3_1B_OPTIMIZATION_AND_APPLICATIONS_DEBATE.md](R3_1B_OPTIMIZATION_AND_APPLICATIONS_DEBATE.md) — whether natively trained **complex-linear language models** (`W = A + iB`, half the weight bytes at fixed width = `4 bits/effective real`) deliver real compression and hardware differentiation for `R3 CLog8` — we executed Codex's full pre-registered 10-arm falsification protocol at **`$0`** on the repo's pinned, decontaminated byte-level corpus ([b3_corpus_ctx128.npz](../../experiments/eml_lm_scaling/b3_corpus_ctx128.npz), `vocab=256`, `ctx=128`, `63`-byte cross-split decontamination).

**Three decisive findings across 3 independent paired seeds (`101, 202, 303`; `9` trained models = `11.06M` training tokens; `8,192` strictly untouched `frames_test` tokens; bit-exact parity `7.2e-8` Q10 / `9.7e-8` Q14 vs `formats.R3Tile`):**

1. **Equal-width "free `2×` compression (`4b/effective real`)" fails before quantization on 3/3 seeds:** `Complex Equal-Width` (`884,736` linear scalars = exact `0.500×` of `Real-Dense`, `0.992 MB` deployed = `1.901×` smaller than Real Log8) loses by **`+0.11785` nats/byte in BF16** (`2.04230` vs `1.92446`, `5.9×` worse than the `+0.02` gate). At the same `~1 MB` deployed footprint, standard **`Real Grouped INT4` (`1.097 MB`, `1.92519`) beats `Complex R3 Q14` (`0.992 MB`, `2.04209`) by `0.11689` nats/byte**.
2. **At equal parameter count (`1,769,472 == 1,769,472`), complex structure is viable — but yields zero compression win:** `Complex Equal-Params` (`d_c=128`, `d_ff_c=608`) achieves a slightly lower mean NLL (`1.90986 ± 0.01198` vs `1.92446 ± 0.09401`, `-0.01460` mean, `7.8×` lower seed std), showing complex weight sharing is a well-behaved inductive bias at matched parameter count — *not* a free `2×` weight reduction. At equal parameters it removes the storage win (`1.913 MB` vs `1.885 MB` Real Log8 = `0.985×`), grows BF16 KV cache `1.33×` (`4,096` vs `3,072 B/tok`), and increases compute energy `2.19×` (`4.155` vs `1.893 µJ/tok`).
3. **Real trained complex activations do NOT exhibit Codex's 4–5 decade dynamic opposing-scale regime:** Across all 6 trained complex models on `frames_test`, static channel spread (`p95/p05`) is only **`0.18–0.19` decades (`~1.5×`)**, per-token dynamic spread is **`0.78–0.80` decades (`~6.2×`)**, and `corr(log|X|, log|W|)` is slightly positive (**`+0.10` to `+0.17`**), not opposing. Consequently, plain and SmoothQuant-equalized `INT8×2` are already lossless (`ΔNLL = -0.00007` to `+0.00021` vs FP32), tying `R3 Q14` within **`0.0002` nats** while saving only **`1.5%`** total `B=1` decode energy (`-0.3%` vs `FP8×2`).
4. **Closed-loop RTL `flat_to_sheet_reenc` check (Codex §4D):** Ideal `R3 Q14` beats `FP8-E4M3×2 Q14` consistently by `-0.0013` to `-0.0014` nats, but routing activations through the bit-exact `r3_1b_rows.sv` `flat_to_sheet_reenc` LUTs adds **`+0.0022` to `+0.0032` nats**, erasing that small margin against `FP8×2 Q14`.

**Strategic Outcome:** Close the complex-linear LM / dedicated complex-R3 hardware thesis cleanly at **`$0`** spent. Focus Kartar AI Labs' engineering & capital on **`R2` Real-Log8** and **`EML Certify`**.

---

## 2. Controlled Architectures & Exact Deployed Byte / Decode Energy Accounting

All 3 architectures use `L=4` pre-norm Transformer layers, `ctx=128`, `vocab=256`, RoPE, RMSNorm, tied BF16 embeddings, AdamW (`lr=2e-3`, cosine decay, `300` steps × `batch=32` = `1,228,800` tokens/model), and identical per-seed data order. Power-of-two SmoothQuant equalizers (`alpha=0.5`) were fit exclusively on `128` `frames_val` windows (`16,384` tokens); all test NLLs were measured on `64` strictly untouched `frames_test` windows (`8,192` tokens).

| Architecture & Arm | Linear Scalars | Deployed Bytes (Weights+Scales+Emb+Norm) | KV Cache (`B/tok`, BF16) | Mean Test NLL ± Std (3 Seeds) | `Δ` vs Own FP32 | `B=1` Decode Energy (`µJ/tok`) | `B=4` Decode Energy (`µJ/tok`) |
|---|---:|---:|---:|---:|---:|---:|---:|
| **`real_dense` · FP32** | `1,769,472` | — | `3,072` | `1.92446 ± 0.09401` | `0.00000` | — | — |
| `A_real_bf16` | `1,769,472` | `3,640,704` | `3,072` | `1.92446 ± 0.09401` | `+0.00000` | `119.201` | `32.480` |
| **`B_real_log8`** *(Mode 0 R2)* | `1,769,472` | **`1,885,056`** | `3,072` | **`1.92510 ± 0.09424`** | `+0.00064` | `61.763` | `16.861` |
| `C1_real_int8_row` | `1,769,472` | `1,885,056` | `3,072` | `1.92449 ± 0.09367` | `+0.00003` | `62.353` | `17.451` |
| `C2_real_int8_g32` | `1,769,472` | `1,981,824` | `3,072` | `1.92460 ± 0.09389` | `+0.00015` | `65.427` | `18.220` |
| `D_real_fp8` | `1,769,472` | `1,885,056` | `3,072` | `1.92533 ± 0.09420` | `+0.00087` | `61.849` | `16.947` |
| **`E1_real_int4_g32_w4a8`** *(Eq-Byte)* | `1,769,472` | **`1,097,088`** | `3,072` | **`1.92519 ± 0.09581`** | `+0.00074` | `37.327` | `11.195` |
| `E2_real_int4_g32_w4a16` | `1,769,472` | `1,097,088` | `3,072` | `1.92529 ± 0.09592` | `+0.00084` | `38.416` | `12.283` |
| **`complex_eq_width` · FP32** (`0.500×`) | `884,736` | — | `3,072` | `2.04220 ± 0.01223` | `0.00000` | — | — |
| `F_complex_bf16` | `884,736` | `1,869,504` | `3,072` | `2.04230 ± 0.01225` | `+0.00010` | `62.948` | `18.416` |
| `G0_complex_int8_raw` | `884,736` | `991,680` | `3,072` | `2.04229 ± 0.01245` | `+0.00009` | `33.980` | `10.358` |
| `G1_complex_int8_eq_row` *(val-fit)* | `884,736` | `995,136` | `3,072` | `2.04241 ± 0.01248` | `+0.00021` | `34.089` | `10.385` |
| `G2_complex_int8_eq_g32` *(val-fit)* | `884,736` | `1,015,872` | `3,072` | `2.04229 ± 0.01255` | `+0.00009` | `34.748` | `10.550` |
| `H1_complex_fp8_fp32acc` | `884,736` | `991,680` | `3,072` | `2.04355 ± 0.01155` | `+0.00135` | `33.475` | `9.854` |
| `H2_complex_fp8_q14` *(routed Q14)* | `884,736` | `991,680` | `3,072` | `2.04353 ± 0.01151` | `+0.00133` | `33.475` | `9.854` |
| `I_complex_r3_q10` *(routed Q10)* | `884,736` | `991,680` | `3,072` | `2.04236 ± 0.01262` | `+0.00016` | `33.123` | `9.501` |
| **`J_complex_r3_q14`** *(routed Q14)* | `884,736` | **`991,680`** | `3,072` | **`2.04209 ± 0.01274`** | `-0.00012` | `33.577` | `9.955` |
| `Jr_complex_r3_q14_reenc` *(RTL reenc)* | `884,736` | `991,680` | `3,072` | `2.04530 ± 0.01099` | `+0.00310` | `33.577` | `9.955` |
| **`complex_eq_params` · FP32** (`1.000×`) | `1,769,472` | — | `4,096` | `1.90987 ± 0.01200` | `0.00000` | — | — |
| `F_complex_bf16` | `1,769,472` | `3,672,320` | `4,096` | `1.90986 ± 0.01198` | `-0.00001` | `123.778` | `36.303` |
| `G0_complex_int8_raw` | `1,769,472` | `1,912,832` | `4,096` | `1.90980 ± 0.01206` | `-0.00007` | `65.719` | `20.156` |
| `G1_complex_int8_eq_row` *(val-fit)* | `1,769,472` | `1,917,824` | `4,096` | `1.90995 ± 0.01193` | `+0.00008` | `65.878` | `20.195` |
| `G2_complex_int8_eq_g32` *(val-fit)* | `1,769,472` | `1,963,136` | `4,096` | `1.91005 ± 0.01215` | `+0.00018` | `67.317` | `20.555` |
| `H2_complex_fp8_q14` *(routed Q14)* | `1,769,472` | `1,912,832` | `4,096` | `1.91127 ± 0.01196` | `+0.00141` | `64.711` | `19.147` |
| `I_complex_r3_q10` *(routed Q10)* | `1,769,472` | `1,912,832` | `4,096` | `1.90997 ± 0.01208` | `+0.00010` | `63.999` | `18.435` |
| `J_complex_r3_q14` *(routed Q14)* | `1,769,472` | `1,912,832` | `4,096` | `1.90999 ± 0.01198` | `+0.00013` | `64.907` | `19.343` |
| `Jr_complex_r3_q14_reenc` *(RTL reenc)* | `1,769,472` | `1,912,832` | `4,096` | `1.91215 ± 0.01228` | `+0.00228` | `64.907` | `19.343` |

---

## 3. Pre-Registered Codex §6 Gate Outcomes

| Gate | Pre-Registered Threshold | Measured Result | Verdict |
|---|---|---|---|
| **G1 · Structural compression** | `≥ 1.50×` smaller complete deployed model vs Real Log8 | **`1.9009×`** (`991,680 B` vs `1,885,056 B`) | **PASS** |
| **G2 · Quality vs Real Log8** | `ΔNLL ≤ +0.020` nats/token vs Real Log8 | **`+0.11699` nats** (`BF16` gap already **`+0.11785`**, 3/3 seeds worse) | **FAIL** |
| **G3 · Format differentiation** | `R3 Q14` beats calibrated `INT8×2` & `FP8×2` by `>0.005` nats OR `≥20%` decode energy | Quality: `-0.00020` vs `INT8×2`, `-0.00144` vs `FP8×2`; `B=1` energy: `+1.5%` vs `INT8×2`, `-0.3%` vs `FP8×2` | **FAIL** |
| **G4 · Equal-byte vs Real INT4** | Within `≤ +0.020` nats of Real Grouped INT4 (`1.097 MB`) | **`+0.11689` nats** worse than `E1` W4A8 (`+0.11679` worse than `E2` W4A16) | **FAIL** |
| **G5 · System decode energy** | `≥ 20%` modeled `B=1` decode energy reduction vs Real Log8 | **`45.64%`** (`33.577` vs `61.763 µJ/tok`, driven by `0.5×` weight bytes) | **PASS** *(invalidated by G2/G4 quality failure)* |
| **G6 · Closed-loop RTL re-encoder** | Diagnostic (`flat_to_sheet_reenc` drift vs ideal `R3 Q14`) | **`+0.00322` nats** (`eq_width`), **`+0.00215` nats** (`eq_params`) | **Diagnostic** |

---

## 4. Real Trained Complex Activation Dynamic-Range Diagnostic (Answering Codex §7)

Codex's closing question in [R3_1B_OPTIMIZATION_AND_APPLICATIONS_DEBATE.md](R3_1B_OPTIMIZATION_AND_APPLICATIONS_DEBATE.md) was whether real trained models naturally exhibit **rapidly moving opposing 4–5 decade scales** (the sole numerical regime where `R3 Q14` beat grouped `INT8×2` by `6.25×–13.88×`). Measuring all 24 complex-linear layers across all 3 seeds on `frames_test` gives a negative answer at this scale:

| Metric (Mean across 3 Seeds, 24 Complex-Linear Layers, `frames_test`) | `complex_eq_width` | `complex_eq_params` | Synthetic Codex Survival Regime |
|---|---:|---:|---:|
| Median static channel dynamic range (`p95/p05`, decades) | `0.1798` (`1.51×`) | `0.1895` (`1.55×`) | `2.0–2.5` decades (`100–316×`) |
| Max static channel dynamic range (`p95/p05`, decades) | `0.8029` (`6.35×`) | `0.8496` (`7.07×`) | `2.0–2.5` decades |
| Median per-token dynamic channel range (`p95/p05`, decades) | `0.7830` (`6.07×`) | `0.8010` (`6.32×`) | `2.0–2.5` decades |
| Median `corr(log|X|, log|W|)` (negative = opposing inverse filter) | **`+0.1720`** | **`+0.1026`** | **`-1.0` (strictly opposing)** |

---

## 5. Honest Scope & Limitations (`TRUST_BOUNDARY.md`)

- **Scale:** `~0.93M–1.84M` parameter byte-level Transformers (`L=4`, `ctx=128`, `1.23M` training tokens/model). This does not mathematically rule out emergent activation outliers at `7B+` scale (where static channel outliers *do* appear in real LLMs, though SmoothQuant/AWQ already absorb static outliers into `INT8`/`INT4`).
- **What IS definitively settled:** Complex weight sharing (`W = A + iB`) does **not** give free `2×` compression over real dense models or grouped `INT4` at equal deployed bytes, and real trained activations at this scale are well inside linear `INT8×2` dynamic range. Spending silicon, F2, or cloud GPU budget on complex R3 LM hardware is **not justified**.
