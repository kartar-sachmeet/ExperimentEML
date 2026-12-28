# Pre-registered held-out 7B/8B validation of full-block Log8

**Protocol v1, frozen 23 December 2026, before any 7B/8B score exists.** This document fixes the models, corpus, configurations, statistics and decision rule for Gate T1-2 in [VENDOR_QUOTES_AND_ASK_BUDGET](../executive/VENDOR_QUOTES_AND_ASK_BUDGET.md). No real 7B or 8B run has been made. Everything verified so far is a local CPU harness check on tiny random models, graded `SMOKE_SYNTHETIC`, which says nothing about any real checkpoint.

Harness: [`experiments/log8_7b_heldout/`](../../experiments/log8_7b_heldout/) · runner [`run_7b_gpu.sh`](../../experiments/log8_7b_heldout/run_7b_gpu.sh) · tests [`tests/test_log8_7b_heldout.py`](../../tests/test_log8_7b_heldout.py).

## Why this study

On the 64-document selection corpus ([R1_FULL_BLOCK_LOG8_64DOC](R1_FULL_BLOCK_LOG8_64DOC.md)) the best full-block design, center8+k2, came within the +0.02 nats/token budget by point estimate only on DeepSeek-R1-Distill-Qwen-1.5B (+0.019492 [+0.009066, +0.029474]). No configuration had an upper endpoint below the budget. Those openings selected the design, so they cannot also validate it. This protocol tests the selected designs at 7B/8B scale on text that played no part in the selection, with a multiplicity correction.

## Gate and stop trigger

**Gate T1-2 passes** if at least one hypothesis in the primary family below passes the Holm step-down test. In words: on this held-out corpus, at least one primary 7B/8B model has a center8+k2, selective-k2 or Log8-QAT center8 configuration whose Holm-adjusted paired-bootstrap upper bound for ΔNLL against BF16 is below **+0.02 nats/token**.

**Stop trigger if no hypothesis passes** (verbatim from Gate T1-2): Track 4 is frozen ($75,000 not committed). Silicon spend stops at Track 1. The plan is re-cut with Antler around quality research and Certify.

Gate T1-2 as written names "center8+k2 or Log8-QAT". Selective-k2 is the same center8+k2 datapath with the second key pass enabled on fewer heads, so this protocol counts it in the center8+k2 family. `gate.py` reports, in addition, the **literal** reading that uses only the center8+k2 and QAT rows of the same m = 12 Holm family. Both readings are reported. Neither can be chosen after seeing the results.

## Models

| Role | Model | Pinned revision |
|---|---|---|
| Primary | `Qwen/Qwen2.5-7B` | `d149729398750b98c0af14eb82c78cfe92750796` |
| Primary | `meta-llama/Llama-3.1-8B` (gated) | `d04e592bb4f6aa9cfee91e2e20afa771667e1d4b` |
| Secondary | `Qwen/Qwen2.5-7B-Instruct` | `a09a35458c702b33eeacc393d103063234e8bc28` |
| Secondary | `deepseek-ai/DeepSeek-R1-Distill-Qwen-7B` | `916b56a44061fd5cd7d6a8fb632557ed4f724f60` |

Only primary models enter the gate. Secondary models are exploratory, use the same harness and cannot cause a pass. Each run records the SHA-256 of every checkpoint file. Qwen2.5-7B's four safetensors hashes are pinned in `eval_7b.WEIGHTS`, and a mismatch fails the run. Llama-3.1-8B is gated, and the public API masks its hashes. They are recorded at download and must be identical in every Llama run and QAT checkpoint.

## Corpus

**The selection corpus was WikiText-2-raw-v1 test articles 1–48 plus the first 16 `eml/*.py` files at `47cd46ab`.** WikiText-2 and WikiText-103 share one 60-article test split (the same parquet file, LFS oid `5f1bea06…`), so a "fresh WikiText-103 test" set would reuse 48 of its 60 articles. The held-out wiki domain therefore takes the unused test articles first, then the WikiText-103 validation split.

| Split | Wiki | Code | Math | Total | Use |
|---|---:|---:|---:|---:|---|
| Held-out | 48 (10 unused test, 38 validation) | 24 | 24 | **96 documents, 12,288 targets** | Scoring only, opened once per run |
| Calibration | 64 (WikiText-103 train) | 16 | 48 (GSM8K train) | 128 | Selective-k2 scoring (first 16/8/8) and QAT training |

- **Sources.** `Salesforce/wikitext@b08601e04326c79dfdd32d625aee71d232d685c3`, `openai/gsm8k@740312add88f781978c0658806c59bc2815b9866` (`main`). Code is Python from this repository at `715efcd9074c9701ee222fe88ae68c678dcdf1cb`: held-out code from `hardware/` and `scripts/`, calibration code from `experiments/eml_lm_scaling/`. That code was written in 2026, after every model's training cutoff. Parquet SHA-256 values are in the manifest.
- **Documents.** Wiki documents are whole articles between top-level title rows, with the selection rule's two equation rows skipped. Math documents pack consecutive GSM8K problems with worked answers until they reach 1,500 characters. Every document has at least 1,500 characters, and the first 6,000 are stored.
- **Disjointness.** A candidate is rejected if any 13-word sequence in its first 3,000 characters appears in any selection document, any calibration document, or any earlier document in the same split (v1.1 pre-evaluation amendment: v1 `aa51be80…` checked cross-split disjointness only and tripped `corpus.openings` on within-split duplicate `vectors.py` before any held-out forward pass ran; v1.1 enforces within-split deduplication too — rejecting 2 code + 3 wiki held-out and 4 code + 1 wiki calibration candidates — and was verified with both `Qwen2.5-7B` and `Llama-3.1-8B` tokenizers across all 96 held-out openings, 32 scoring openings, and 128 QAT windows). No source key appears in two splits. GSM8K test problems are public and may be in pretraining data. That affects BF16 and Log8 equally in a paired difference, but it means "held-out" here means disjoint from our selection, not unseen by the model.
- **Scoring window.** As in the prior studies, each document resets at BOS and scores the next 128 tokens.
- **Frozen hashes (v1.1).** `corpus/manifest.json` SHA-256 **`9ace2507cc915574a13e09c942e0a23206ad69ceaa62b2a398406dbfb83b0c0d`**; `heldout_v1.jsonl` `21a18e777204143953041003d9c28a3b0f7fe06c87d189a71b20c02454862e59`; `calibration_v1.jsonl` `a7e3f4d8d6ffeadbe031edf8b4c8d1a02d97c5187a3b9330ec4355a15ce0a505`. The runner and `corpus.verify` fail closed on any mismatch. Rebuild with `python -m experiments.log8_7b_heldout.corpus build <rows_dir>` from the pinned parquet files.

## Configurations

All Log8 and INT8 rows run `Block` from [r1_full_block_log8.py](../../experiments/eml_lm_scaling/r1_full_block_log8.py) unchanged, under the [arithmetic contract](R1_FULL_BLOCK_LOG8.md#arithmetic-contract): Q14 PE sums, Q18 logs, Q20 linear drains, Log8 bytes for every weight, activation, Q, K, V and P operand, integer norms, softmax and SwiGLU. BF16 means BF16 parameters with FP32 computation (TF32 off), through `r1_q14_model.evaluate`.

| Name | Description | Primary family |
|---|---|---|
| BF16 | Reference | — |
| INT8-full | Matched integer block with signed INT8 operands | Secondary |
| center8 | One key byte after subtracting the first post-RoPE key per sequence and KV head | Secondary |
| center8-k2 | center8 plus the re-encoded key residual as a second byte and second QK pass, Q20 residual | **Yes** |
| center8-k2@10 | As above with Q10 residual writes (the common 25-bit register in the 64-doc sweep) | **Yes** |
| center8-k2@8 | Q8 residual writes | Secondary |
| selective-k2:p | center8-k2 with the second byte only on the top fraction p of (layer, KV head) pairs, p ∈ {0.125, 0.25, 0.5} | **Yes** (three) |
| qat-center8 | One-byte center8 on Log8-QAT weights, compared with the **original** BF16 model | **Yes** |

Selective-k2 with p = 0 and p = 1 equals center8 and center8-k2 bit for bit, which the tests check, so neither is a separate hypothesis.

**GPU execution is bit-exact to the CPU reference.** The two CPU-only C++ kernels, the AVX2 PE dot and the Q18 log encoder, have torch ports in [backend.py](../../experiments/log8_7b_heldout/backend.py). `Block`'s three floating-point steps run on the host CPU on every device: the weight encoder, the log of each weight-row scale and RoPE cos/sin. A one-ulp CUDA libm difference would otherwise flip Q20 roundings. Before any real run, `eval_7b.py --selftest` must reproduce the C++ logits exactly on tiny Qwen2 and Llama models on the target GPU, or the runner stops.

## Selective k2

The calibration split is scored first, and that fixes the selection before any held-out score exists. Each (layer, KV head) gets the relative energy of the post-RoPE centered-key residual left by the first Log8 byte, Σ‖k − k̂‖² / Σ‖k‖², measured in the center8-k2 block. That is the pre-registered ranking metric. The RMS of the exact score correction q·(k − k̂)/√d is recorded for comparison, along with its Spearman correlation. The top ⌊p·N + ½⌋ pairs receive k2, with ties broken by (layer, head). That is 14/28/56 of Qwen2.5-7B's 112 pairs and 32/64/128 of Llama-3.1-8B's 256. The selection JSON is hashed into the run plan.

## Log8-aware QAT

[qat_log8.py](../../experiments/log8_7b_heldout/qat_log8.py) fake-quantizes with the repository's float Log8 encoder and a straight-through gradient. It covers decoder weights per output row, projection inputs per token, and post-RoPE Q, V and centered K. Modes are `kproj` (k_proj only), `lora` (rank 8 on all seven projections, merged into BF16 on save) and `block` (block-wise reconstruction to the BF16 layer output). It trains on the calibration split only, with KL to the original BF16 distribution as the loss. Norms, SwiGLU, P and residual rounding stay float during training. The exact integer block is applied only in evaluation. One QAT checkpoint per primary model may enter the gate as `qat-center8`, and its mode and step count must be fixed before its held-out run. The default is `kproj`, 200 steps, lr 1e-4, batch 4, 256 tokens.

## Statistics

- **Per document.** Summed NLL, top-1 agreement with BF16 and accuracy. PPL is exp(pooled NLL).
- **Bootstrap.** 20,000 paired draws (NumPy seed 20261219) of whole documents with replacement within each domain (wiki, code, math), indices shared across modes, pooled ratio estimator. This is the estimator of the 64-doc study, generalized from two strata to three. With the original two strata it reproduces the earlier code exactly (tested).
- **Hypotheses.** For each of the 12 primary (model, configuration) pairs, H0: ΔNLL ≥ +0.02 against H1: ΔNLL < +0.02. One-sided α = 0.025, the level of the upper endpoint of a two-sided 95% interval. The bootstrap p-value is (1 + #{Δ* ≥ 0.02}) / (B + 1).
- **Holm-Bonferroni step-down over all 12.** Rank by p. The hypothesis at rank i (from 0) uses the 1 − α/(12 − i) percentile of its draws as its adjusted upper bound. It passes only if that bound is below +0.02 and every earlier hypothesis passed. A configuration that is not run (for example no QAT) stays in m with p = 1 and fails. `gate.py` computes the decision from the saved per-document scores of both models. Runs graded `SMOKE_SYNTHETIC` are rejected.
- **Sensitivity.** At 64 documents the paired interval half-width was about 0.010 nats/token. At 96 documents, the first-ranked hypothesis, tested at α/12, needs a point estimate below roughly +0.008. The design can pass only configurations whose true penalty is well under the budget. The point estimate of +0.019492 seen on DeepSeek-1.5B would not pass.
- **Reported, not gated.** PPL, agreement and accuracy with intervals. Per-domain deltas. Secondary configurations and models. Residual register extrema and signed widths per mode.

## Modeled R2 energy for fractional k2

[selective_k2.py](../../experiments/log8_7b_heldout/selective_k2.py) calls [system_energy.py](../../hardware/r2_tile/system_energy.py) unchanged with the R2 v2 activity. In that model every k2-dependent term is linear in `passes` per (layer, KV head): QK matrices, K payload and scales, attention reads, drains and key encodes. A fraction f of pairs is therefore exactly passes = 1 + f. Both endpoints are compute-bound, so the energy is the affine interpolation between center8 and center8+k2. The test re-evaluates the model at fractional passes directly and matches to 1e-12.

| B=4, HBM2, 45 nm SRAM | mJ/token | vs INT8 (17.9175) | vs BF16-input Q14 (33.1306) |
|---|---:|---:|---:|
| k2 on 0% of pairs (center8) | 17.3382 | −3.23% | −47.67% |
| 12.5% | 17.4297 | −2.72% | −47.39% |
| 25% | 17.5212 | −2.21% | −47.11% |
| 50% | 17.7042 | −1.19% | −46.56% |
| 100% (center8+k2) | 18.0703 | +0.85% | −45.46% |

**Log8 beats both INT8 and BF16 at B=4 while the k2 fraction is below 0.791344**, or at most 44 of the R2 workload's 56 pairs. It beats BF16 at every fraction. At B=1 it beats both at every fraction (63.7138–64.4459 against 65.6284 and 122.7610). Grade: pre-layout gate-level VCD to analytic model, as in [R2_SILICON_ARCHITECTURE](R2_SILICON_ARCHITECTURE.md). The modeled workload is the DeepSeek-R1-Distill-Qwen-1.5B decode step. A fraction selected on a 7B/8B model is carried over as a fraction, not re-modeled at 7B geometry.

## Execution

```bash
# Locally, no GPU, no download: checks and plan only, then the synthetic smoke run.
experiments/log8_7b_heldout/run_7b_gpu.sh --dry-run --model llama3.1-8b --qat kproj
experiments/log8_7b_heldout/run_7b_gpu.sh --smoke
# On an existing CUDA machine with at least 24 GB free (one GPU per model):
experiments/log8_7b_heldout/run_7b_gpu.sh --model qwen2.5-7b --budget-guard 40 --qat kproj
HF_TOKEN=... experiments/log8_7b_heldout/run_7b_gpu.sh --model llama3.1-8b --budget-guard 40 --qat kproj
python -m experiments.log8_7b_heldout.gate runs/log8_7b_heldout/{qwen2.5-7b,llama3.1-8b}/heldout.json \
    --json gate.json --markdown gate.md
```

- **Preflight.** The runner fails closed with exit 2 on any of: evaluated code not committed, a corpus hash mismatch, missing dependencies or `g++`, no CUDA device, less than 24,000 MiB free, no budget, unknown price, or a self-test mismatch. With less than 30,000 MiB free it streams decoder layers from host memory one at a time.
- **Pricing.** On H100 it charges $6.88 per GPU-hour, one-eighth of the published `p5.48xlarge` rate. Otherwise pass `--usd-per-hour`.
- **Budget guard.** After every (mode, batch) it projects total cost from measured time and exits with code 3 when the projection exceeds the budget. Progress is kept and the run resumes. With QAT the budget is split evenly between training and evaluation.
- **Cost.** Throughput of the exact Log8 dot on a GPU has not been measured. One 4-document batch of a Log8 mode is about 3.6×10¹² table-lookup terms for Qwen2.5-7B and 4.1×10¹² for Llama-3.1-8B. With 24 batches × 8 non-BF16 modes plus 8 calibration batches, a rate of 10¹¹ terms/s would give about 2 GPU-hours, roughly $14 per model at the H100 rate. The guard, not this estimate, controls spend.
- **Outputs.** `heldout.json` holds the plan, per-document scores for every mode, summaries, per-domain intervals, within-model Holm, selection and energy. `heldout.md` is the readable report. Each run plan pins the commit's source digests, checkpoint hashes, corpus manifest, selection and QAT checkpoint hashes, torch and transformers versions.

## Deviations

Any change after the first real held-out score (models, corpus, configurations, metric, α, margin, m or the selection rule) makes a new protocol version. Results under v1 are still reported. A failed or interrupted run is reported with its exit code, not silently rerun with different settings. Reruns that resume from progress files under the same plan are not deviations.

## Local verification (23 December 2026, CPU only)

- **Bit-exact ports.** On random inputs the torch Log8/INT8 dot and Q18 encoder equal the C++ kernels. That includes zero and negative-zero codes, packed weights, power-of-two edges and int32 wraparound at k = 200,000.
- **Whole-model equality.** On tiny Qwen2 and Llama GQA decoders (2 layers, 8 query and 2 KV heads, RoPE, RMSNorm, SwiGLU, Qwen2 QKV biases), logits from the torch backend equal the C++ backend in every mode. Selective-k2 at 0 and 1 equals center8 and center8-k2.
- **Gate machinery.** The bootstrap reproduces the existing 64-doc estimator exactly. The energy wrapper reproduces 17.3382 / 18.0703 / 17.9175 / 33.1306 mJ/token and the 0.791344 crossover.
- **Runner and QAT.** Smoke runs resume from progress, and the budget guard exits with code 3. Two QAT steps in each mode give finite straight-through gradients and a lower loss on the training batch. `run_7b_gpu.sh --dry-run` and the fail-closed paths behave as specified.
- **Not shown.** None of this shows anything about real model quality, GPU throughput or GPU bit-exactness on real hardware. The GPU self-test does that at run time.
