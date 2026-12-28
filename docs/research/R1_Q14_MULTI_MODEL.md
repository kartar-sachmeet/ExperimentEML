# Decision 1A · Exact Q14 across three causal language models

**Log8-Q14 lowered pooled loss relative to INT8-Q14 on all three checkpoints. DeepSeek’s near-match to BF16 did not repeat.** Both new checkpoints showed a measurable Log8 penalty relative to BF16, larger for SmolLM2 (+0.05254 nats/token) than Pythia (+0.01141). Retain Log8 for projection loss comparisons and benchmark INT8 when CPU throughput matters. INT8 scored over twice as many targets per second in all three runs.

The advantage depends on the metric and domain. On Pythia, Log8 predicted 38 more true targets than INT8 but matched 21 fewer BF16 choices. Its agreement interval spans zero. Pythia’s pooled loss improvement came from WikiText, with no clear advantage on Python. SmolLM2 gained 45 correct targets over INT8, though its accuracy interval also spans zero.

One checkpoint per architecture cannot isolate the effect of architecture from scale, training, tokenizer or source precision. The shared openings are paired evidence within each model. They do not provide three independent samples of documents. Test fresh documents and more checkpoints per family before generalizing further.

## Teacher-forced results

All counts are out of 8,192 next-token targets per checkpoint. Agreement counts matches with that model’s BF16 reference. Accuracy counts matches with the actual target.

| Model | Mode | NLL (nats/token) | PPL | Agreement | Accuracy | Wall s | CPU targets/s |
|---|---|---:|---:|---:|---:|---:|---:|
| DeepSeek | BF16 | 4.568220 | 96.3725 | 8,192 (100.00%) | 2,556 (31.20%) | 145.662 | 56.240 |
| DeepSeek | INT8-Q14 | 4.622694 | 101.7679 | 6,981 (85.22%) | 2,536 (30.96%) | 225.636 | 36.306 |
| DeepSeek | Log8-Q14 | 4.568994 | 96.4470 | 7,435 (90.76%) | 2,576 (31.45%) | 578.953 | 14.150 |
| SmolLM2 | BF16 | 2.933903 | 18.8009 | 8,192 (100.00%) | 3,607 (44.03%) | 39.094 | 209.545 |
| SmolLM2 | INT8-Q14 | 3.035197 | 20.8051 | 6,959 (84.95%) | 3,522 (42.99%) | 77.387 | 105.857 |
| SmolLM2 | Log8-Q14 | 2.986444 | 19.8151 | 7,193 (87.81%) | 3,567 (43.54%) | 194.065 | 42.213 |
| Pythia | BF16 | 3.287741 | 26.7823 | 8,192 (100.00%) | 3,216 (39.26%) | 34.735 | 235.843 |
| Pythia | INT8-Q14 | 3.322895 | 27.7405 | 7,428 (90.67%) | 3,184 (38.87%) | 60.079 | 136.354 |
| Pythia | Log8-Q14 | 3.299153 | 27.0897 | 7,407 (90.42%) | 3,222 (39.33%) | 147.216 | 55.646 |

## Paired differences

Each row subtracts the second mode from the first. Brackets give pointwise 95% percentile intervals. The last column counts documents with strictly lower loss for the first mode.

| Model | Comparison | NLL | PPL | Agreement (pp) | Accuracy (pp) | Wins / 64 |
|---|---|---:|---:|---:|---:|---:|
| DeepSeek | INT8-Q14 minus BF16 | +0.05447 [+0.03998, +0.06852] | +5.395 [+3.776, +7.231] | -14.783 [-15.723, -13.879] | -0.244 [-0.586, +0.110] | 14 |
| DeepSeek | Log8-Q14 minus BF16 | +0.00077 [-0.00684, +0.00844] | +0.075 [-0.668, +0.815] | -9.241 [-9.900, -8.582] | +0.244 [-0.085, +0.598] | 33 |
| DeepSeek | Log8-Q14 minus INT8-Q14 | -0.05370 [-0.06920, -0.03745] | -5.321 [-7.236, -3.549] | +5.542 [+4.651, +6.433] | +0.488 [+0.098, +0.891] | 50 |
| SmolLM2 | INT8-Q14 minus BF16 | +0.10129 [+0.09171, +0.11113] | +2.004 [+1.686, +2.366] | -15.051 [-16.138, -14.062] | -1.038 [-1.501, -0.562] | 0 |
| SmolLM2 | Log8-Q14 minus BF16 | +0.05254 [+0.04549, +0.05974] | +1.014 [+0.846, +1.204] | -12.195 [-12.915, -11.487] | -0.488 [-0.903, -0.061] | 4 |
| SmolLM2 | Log8-Q14 minus INT8-Q14 | -0.04875 [-0.05890, -0.03883] | -0.990 [-1.269, -0.750] | +2.856 [+1.880, +3.833] | +0.549 [-0.024, +1.123] | 60 |
| Pythia | INT8-Q14 minus BF16 | +0.03515 [+0.02941, +0.04132] | +0.958 [+0.762, +1.183] | -9.326 [-9.961, -8.716] | -0.391 [-0.708, -0.061] | 5 |
| Pythia | Log8-Q14 minus BF16 | +0.01141 [+0.00648, +0.01628] | +0.307 [+0.169, +0.458] | -9.583 [-10.181, -8.972] | +0.073 [-0.256, +0.403] | 20 |
| Pythia | Log8-Q14 minus INT8-Q14 | -0.02374 [-0.03157, -0.01627] | -0.651 [-0.881, -0.441] | -0.256 [-1.001, +0.500] | +0.464 [+0.049, +0.879] | 50 |

| Log8-Q14 minus INT8-Q14 | WikiText NLL | Python NLL |
|---|---:|---:|
| DeepSeek | -0.04352 [-0.06327, -0.02472] | -0.08423 [-0.10958, -0.05675] |
| SmolLM2 | -0.04489 [-0.05646, -0.03381] | -0.06035 [-0.08302, -0.04029] |
| Pythia | -0.03222 [-0.04096, -0.02371] | +0.00168 [-0.01335, +0.01635] |

## What was measured

[DeepSeek-R1-Distill-Qwen-1.5B](R1_Q14_FULL.json) is the existing [Qwen2 study](R1_Q14_MODEL.md). The two additional CPU runs use [SmolLM2-360M](R1_Q14_SMOLLM2.json) and [Pythia-410m](R1_Q14_PYTHIA.json). Each JSON records the per-document scores and token hashes, batch timings, source fingerprints, all paired intervals and domain breakdowns.

- SmolLM2 uses Llama blocks with seven projections each. The 32 blocks and tied vocabulary head give 225 biasless projections. Embedding lookup stays in floating point even though the head shares its weight.
- Pythia uses GPT-NeoX blocks with fused QKV, attention output and two MLP projections. All 96 block projections have bias. Its untied, biasless head brings the count to 97.
- DeepSeek has 197 projections including its untied head. Its original measurements were reused. The [frozen runner](../../tests/fixtures/q14/full_model.py.txt) preserves the published source fingerprint.

Each model sees the same 48 WikiText test articles and 16 Python files in the [expanded study](R1_LOG_EXPANDED.md). Each opening resets context. The new runs prepend exactly one BOS (ID 0) to the first 128 tokens without automatic special tokens. Tokenizers can cover different amounts of text. Compare mode differences within checkpoints. Raw perplexities across tokenizers do not rank models.

The new runs load parameters as FP32, round them to BF16 once and promote to FP32 for all three modes. This deliberately rounds Pythia’s FP16 checkpoint too. The BF16 reference uses FP32 computation. Eager Hugging Face forward handles masks, positions and architecture-specific output processing. Each mode must invoke every discovered projection exactly once. Both Q14 modes encode activation vectors and weight rows using the original absolute-maximum scales and compute signed integer dots with the [AVX2 kernel](../../experiments/eml_lm_scaling/r1_q14_kernel.cpp) matching [pe.sv](../../hardware/r1_local/pe.sv). Scaling, bias, attention products, norms, nonlinearities, residuals and scoring stay in floating point. This tests projection arithmetic only.

The [report](../../experiments/eml_lm_scaling/r1_q14_report.py) resamples whole documents with replacement within each domain, sharing indices across formats for 10,000 draws (NumPy seed 20261219). PPL differences subtract exponentiated pooled NLLs in each draw. Intervals reflect variation among these openings. They carry no multiple-comparison correction and give no uncertainty estimate over models, training seeds or CPU timing. An interval crossing zero does not establish equivalence.

Rates divide total targets by summed wall seconds over eight batches of eight. Each mode includes first-use encoding and packing where applicable, forward, output head and scoring. Compilation, model loading, input preparation and atomic progress writes are excluded. The shared i9-9980HK ran other jobs concurrently. These are teacher-forced CPU observations with eight threads, with no inference about FPGA energy, generation latency or reasoning.

## Reproduce locally

Use PyTorch 2.15.0+cpu, Transformers 4.57.3, GCC with AVX2 and OpenMP, Git history including the expanded corpus revision, and the expanded study’s verified rows.json and test.parquet. Download the five files per checkpoint into separate directories. The runner operates offline. The JSON plans include SHA-256 hashes for every input file.

```bash
set -e
fetch_model() {
    mkdir -p "$3"
    for file in config.json tokenizer.json tokenizer_config.json special_tokens_map.json model.safetensors
    do
        curl -fLsS "https://huggingface.co/$1/resolve/$2/$file" -o "$3/$file"
    done
}
fetch_model HuggingFaceTB/SmolLM2-360M f8027fd0eaeea54caa13c31d31b9fdc459c38b49 /tmp/smol
fetch_model EleutherAI/pythia-410m 9879c9b5f8bea9051dcb0e68dff21493d67e9d4f /tmp/pythia
export HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES="" TOKENIZERS_PARALLELISM=false
export OMP_WAIT_POLICY=PASSIVE OMP_NUM_THREADS=8 MKL_NUM_THREADS=8 OPENBLAS_NUM_THREADS=1 MALLOC_ARENA_MAX=2
python -m experiments.eml_lm_scaling.r1_q14_multi_model /tmp/smol --projections 225 \
    --progress /tmp/smol-progress.json --output /tmp/smol-report.json
python -m experiments.eml_lm_scaling.r1_q14_multi_model /tmp/pythia --projections 97 \
    --progress /tmp/pythia-progress.json --output /tmp/pythia-report.json
```

Rerun the same command to resume. Keep progress and reports outside the checkpoint folder. Each finished batch-mode is saved atomically. The plan guards against input, source, thread and library changes. Packed weights live in memory, so restarting can add packing time. The inherited memory guard waits below 10 GiB available RAM.

For new checkpoints, independently count projections including the head. The [runner](../../experiments/eml_lm_scaling/r1_q14_multi_model.py) supports ordinary dense AutoModelForCausalLM graphs with explicit Linear modules and converts GPT-2 Conv1D weights to row-major Linear form. [Tests](../../tests/test_r1_q14_multi_model.py) include a tiny GPT-2. Audit architectures with functional or custom projections separately. Module counts cannot detect invisible functional operations. Conditional experts, repeated modules and remote custom code are outside this qualification.
