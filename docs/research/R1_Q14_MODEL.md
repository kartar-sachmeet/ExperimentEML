# DeepSeek-R1-Distill-Qwen-1.5B with local PE arithmetic

[Measured batches](R1_Q14_MODEL.json) · [Runner](../../experiments/eml_lm_scaling/r1_q14_model.py) · [AVX2 kernel](../../experiments/eml_lm_scaling/r1_q14_kernel.cpp) · [Checks](../../tests/test_r1_q14_model.py) · [Expanded study](R1_LOG_EXPANDED.md)

## Exact Q14 on 64 documents · 21 December 2026

[Document scores, timings and intervals](R1_Q14_FULL.json) · [Report generator](../../experiments/eml_lm_scaling/r1_q14_report.py) · [Report and resume tests](../../tests/test_r1_q14_report.py)

**Log8 Q14 lowered NLL relative to INT8 Q14 on 50 of 64 documents** (36 of 48 WikiText and 14 of 16 Python). It matched 454 more baseline choices and got 40 more targets right. Its NLL difference from BF16 was +0.00077 nats/token, with a paired interval spanning zero. INT8 Q14 scored 2.57 times as many targets per second on this host. These results favor Log8 for projection fidelity and INT8 for CPU throughput in this run.

The run used the pinned DeepSeek-R1-Distill-Qwen-1.5B weights, 48 WikiText and 16 Python openings from the [expanded study](R1_LOG_EXPANDED.md). Each opening starts a new context and contributes 128 next-token targets. All 64 token ID hashes match that study. BF16 means checkpoint weights promoted to FP32. Both Q14 paths encode weights and projection inputs at all 197 linear layers including the vocabulary head. Only the dot products use the local PE integer arithmetic. Embeddings, attention, nonlinearities, residuals and row scaling remain on the host.

| Mode | NLL (nats/token) | PPL | Top-1 matches vs BF16 | Correct targets | Wall seconds | CPU tokens/s |
|---|---:|---:|---:|---:|---:|---:|
| BF16 | 4.568220 | 96.3725 | 8,192 (100.00%) | 2,556 (31.20%) | 145.662 | 56.240 |
| INT8-Q14 | 4.622694 | 101.7679 | 6,981 (85.22%) | 2,536 (30.96%) | 225.636 | 36.306 |
| Log8-Q14 | 4.568994 | 96.4470 | 7,435 (90.76%) | 2,576 (31.45%) | 578.953 | 14.150 |

### Paired differences

Each cell gives the first mode minus the second with a pointwise 95% percentile interval. Agreement and accuracy differences are percentage points. Each of 10,000 draws resamples whole documents with replacement within each domain, sharing indices across modes (NumPy seed 20261219). Perplexity differences use the exponential of each mode's pooled NLL in each draw. These intervals describe variation among the sampled openings. They do not measure timing uncertainty or general reasoning quality.

| Comparison | NLL | PPL | Agreement (pp) | Accuracy (pp) |
|---|---:|---:|---:|---:|
| INT8-Q14 minus BF16 | +0.05447 [+0.03998, +0.06852] | +5.395 [+3.776, +7.231] | -14.783 [-15.723, -13.879] | -0.244 [-0.586, +0.110] |
| Log8-Q14 minus BF16 | +0.00077 [-0.00684, +0.00844] | +0.075 [-0.668, +0.815] | -9.241 [-9.900, -8.582] | +0.244 [-0.085, +0.598] |
| Log8-Q14 minus INT8-Q14 | -0.05370 [-0.06920, -0.03745] | -5.321 [-7.236, -3.549] | +5.542 [+4.651, +6.433] | +0.488 [+0.098, +0.891] |

### Reproduce offline

On a shared i9-9980HK with GCC 16.2.1 and PyTorch 2.15.0+cpu, eight batches each scored eight documents. Timings include the forward pass, first-use weight encoding and packing, activation encoding, head and scoring. They exclude compilation, model loading, corpus preparation and progress writes. Each mode's rate divides 8,192 by its summed seconds. Concurrent local work affects these rates. The projection benchmark below measures a different workload.

Use the expanded study's local checkpoint and verified rows and Parquet files. The runner extracts the original Python inputs from Git revision `47cd46ab` in a temporary directory so edits to those files cannot change the evaluation. Each finished mode is saved atomically in `~/.local/share/r1-direct32/q14-avx2/full.json`. Repeat the command to resume with the same inputs, sources and thread count. Packed weights live in memory and are rebuilt on first use after a restart. The report checks agreement against saved predictions before omitting the top IDs from the published file.

```bash
export PYTHONPATH=/tmp/r1-timing.DRR1XM/lib HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=""
export OMP_WAIT_POLICY=PASSIVE OMP_NUM_THREADS=8 MKL_NUM_THREADS=8 OPENBLAS_NUM_THREADS=1
export MALLOC_ARENA_MAX=2 TOKENIZERS_PARALLELISM=false
.venv/bin/python -m experiments.eml_lm_scaling.r1_q14_model /tmp/r1-timing.DRR1XM/model --full
.venv/bin/python -m experiments.eml_lm_scaling.r1_q14_report docs/research/R1_Q14_FULL.json
```

## AVX2 projection benchmark · 21 December 2026

The [benchmark](../../experiments/eml_lm_scaling/r1_q14_bench.py) compares the [original two-thread kernel](../../tests/fixtures/q14/r1_q14_kernel.cpp) from `d206971` with raw and prepacked calls on the same deterministic byte matrices. Throughput is in Gop/s, counting two operations per term. Each row uses 64 activation vectors, one warmup and the median of five timed calls per path on a shared i9-9980HK with GCC 16.2.1. The original always uses two threads and was timed again in each run. Speedup divides packed throughput by that run's original throughput. Every result matched the original. Timings include output allocation and exclude compilation, input generation, packing, encoding, scaling and the model graph. The 0.80 tokens/s figure below remains the historical full-run result.

| Format | Input × output | New threads | Original | Raw | Packed | Speedup |
|---|---:|---:|---:|---:|---:|---:|
| Log8 | 1536 × 1536 | 2 | 2.524 | 14.743 | 15.625 | 6.190× |
| Log8 | 1536 × 8960 | 2 | 2.645 | 14.336 | 16.926 | 6.400× |
| Log8 | 8960 × 1536 | 2 | 2.706 | 19.635 | 20.288 | 7.498× |
| INT8 | 1536 × 1536 | 2 | 26.428 | 39.640 | 39.544 | 1.496× |
| INT8 | 1536 × 8960 | 2 | 26.773 | 39.998 | 40.077 | 1.497× |
| INT8 | 8960 × 1536 | 2 | 25.701 | 42.963 | 42.724 | 1.662× |
| Log8 | 1536 × 1536 | 8 | 2.507 | 44.875 | 47.879 | 19.095× |
| Log8 | 1536 × 8960 | 8 | 2.576 | 46.000 | 49.388 | 19.174× |
| Log8 | 8960 × 1536 | 8 | 2.670 | 45.972 | 50.207 | 18.803× |
| INT8 | 1536 × 1536 | 8 | 29.209 | 138.978 | 141.812 | 4.855× |
| INT8 | 1536 × 8960 | 8 | 27.724 | 145.464 | 145.949 | 5.264× |
| INT8 | 8960 × 1536 | 8 | 25.574 | 156.069 | 156.050 | 6.102× |

```bash
for threads in 2 8; do
  OMP_WAIT_POLICY=PASSIVE OMP_NUM_THREADS=$threads .venv/bin/python -m experiments.eml_lm_scaling.r1_q14_bench --rows 64
done
```

The new kernel reuses weight panels across activation rows. Log8 uses byte shuffles to build two unsigned 16-bit factors. Taking the high half of `(2 × coeff) × 2^(15 − min(octave,15))` gives the exact truncated magnitude because every coefficient is below 2¹⁵. Sign is applied afterward. INT8 sign-extends bytes in registers. Both reductions wrap modulo 2³² like the PE. Tests compare scalar and SIMD paths with Icarus and the frozen kernel on every byte pair, plus sampled matrices, tails and overflow cases against independent expectations.

Call `dots = kernel()`, then `dots(x, pack_weights(w, "Log8"), "Log8")` with the packed snapshot reused across calls. INT8 uses the same byte layout for both paths. For frozen model inference pass a shared dictionary as `project(..., cache=cache)` and clear it after weight changes. The runner caches both formats for multi-pair runs, costing about 2.88 GiB for codes plus row scales. It writes to `~/.local/share/r1-direct32/q14-avx2`. The original [runner snapshot](../../tests/fixtures/q14/r1_q14_model.py.txt) and kernel retain the hashes in the 19 December report.

## Results · 19 December 2026

**Log8 Q14 came closest to the baseline on loss and top-choice agreement. INT8 Q14 predicted three more targets correctly than Log8 Q14.** These four short prefixes give a small arithmetic check. They cannot establish a general accuracy ranking. The fixed subset takes the first two WikiText articles (start rows 1 and 32) and the first two Python files (`eml/algebra_layer.py` and `eml/algo_discovery.py`) from the expanded corpus. Each of two batches pairs one article with one file, scoring 128 targets apiece.

| Projection | NLL (nats/token) | Δ vs baseline | Top-1 agreement | Correct / 512 | Token accuracy | CPU tokens/s |
|---|---:|---:|---:|---:|---:|---:|
| BF16 source, FP32 | 4.89138 | 0 | 100% | 144 | 28.13% | 22.76 |
| INT8 decoded | 4.92493 | +0.03354 | 85.55% | 143 | 27.93% | 10.85 |
| INT8 Q14 | 4.92745 | +0.03606 | 84.18% | 148 | 28.91% | 6.87 |
| Log8 decoded | 4.90312 | +0.01173 | 86.72% | 141 | 27.54% | 7.52 |
| Log8 Q14 | 4.89524 | +0.00385 | 90.23% | 145 | 28.32% | 0.80 |

Relative to its own decoded proxy, INT8 Q14 changed 58 top choices and added 0.00252 nats/token. Log8 Q14 changed 54 and reduced loss by 0.00788. For both formats the change in loss was positive on the first pair and negative on the second. Use the integer path for fidelity checks before relying on a proxy ranking.

Throughput divides 512 by summed wall seconds for forward passes, on-demand encoding, output head and scoring. It excludes compilation, model loading, corpus preparation and checkpoint writes. The two-thread runs shared an i9-9980HK with other work (GCC 16.2.1, PyTorch 2.15.0+cpu). Peak process RSS was 3,882,808 KiB. Log8 Q14 took 636.49 s across both batches, limiting the sample. These are teacher-forced CPU rates.

## Arithmetic checks

Icarus matched all 65,536 byte pairs per format for the scalar and vectorized kernel, including both signs of zero, and eight accumulated vectors per format split between 1,536 and 8,960 terms. Clear loads the first product. The test drives the default unpipelined PE. Additional checks compare random full-width dots against the tile reference, exercise bias, zero rows, scaling and a biasless head, and reconstruct the saved agreement and loss summary. The exhaustive claim covers individual terms only.

## Measurement boundary

All five passes use the same teacher-forced prefixes, BOS, causal mask and next-token targets. Each pass starts from the BF16 checkpoint. The BF16 row uses FP32 projection math with BF16-source weights. Both operands are quantized in the other four rows, including the final untied 151,936-way vocabulary head. Every pass checks that all 197 linear modules (seven per block across 28 blocks plus the head, 1,543,569,408 weights) ran once. Embedding lookup, norms, rotary positions, attention including score and value products, nonlinearities, residuals and scoring stay in the host model. This measures projection arithmetic only. It gives no whole-FPGA bit-accuracy, timing, power, generation or reasoning result.

Each activation vector and output weight row uses its own absolute maximum, with scale 1 for all zeros. The [pilot](../../experiments/eml_lm_scaling/r1_log_quality.py) defines both encoders. INT8 rounds 128 times the normalized operand to nearest even and clamps to [-128,127]. Log8 stores sign and a magnitude code computed by rounding 1 − 8 log₂(max(|x|, 2⁻¹⁶)) to nearest even, clipping to [1,127], then setting magnitudes below 2⁻¹⁶·⁷⁵ to zero. The proxy decodes and rescales operands before FP32 linear operations. Its JSON keys are INT8 and Log8. The Q14 variants recompute inputs from their own evolving hidden states.

The [PE](../../hardware/r1_local/pe.sv) multiplies signed INT8 codes directly. For nonzero Log8 magnitudes a,b it takes k = a+b−2, selects [16384,15024,13777,12634,11585,10624,9742,8933] at k mod 8, shifts right by floor(k/8) and applies XOR sign. Both signed zeros give zero. The CPU maps zeros to exponent 127 because every exponent sum above 112 already truncates to zero. In the original kernel, adding packed indices places sign parity at bit 8. The 768-entry table includes both signs and the double-negative carry. The worst absolute partial sum is 8,960 × 16,384 = 146,800,640, safely inside signed 32 bits even with reordered reduction. Only after the full sum does the host convert to FP32, divide by 16,384, multiply by activation then weight scale and add FP32 bias where present. Weight conversion uses 1,024-row blocks in the integer path and the expanded runner's 4,096-row blocks for FP32.

For fixed codes INT8 has no product truncation relative to its ideal decoded dot. FP32 operand scaling, reduction order and output rounding can still change subsequent quantization decisions. Log8 also truncates small products. End-to-end differences include all these effects. The historical proxy uses batches of two documents with quantized inputs throughout. Use its matched measurements here for comparisons because the expanded run used a different batch layout.

## Offline reproduction

Use revision `d206971` for the historical runner and progress path described here. The same commands on the current checkout use the accelerated kernel and its separate progress directory.

Use the previously frozen expanded-study inputs in `~/.local/share/r1-direct32/20261219-quality-large` and the checked local model. The runner verifies the model, tokenizer, extracted rows, Parquet and Python manifest. It waits below 10 GiB MemAvailable before loading and between passes. The atomic `progress.json` in `~/.local/share/r1-direct32/20261219-q14` stores source hashes, prefix hashes, per-document loss sums, counts, top IDs and timings. Rerunning skips completed passes after checking compatibility. Increasing `--pairs` adds the next WikiText and Python prefixes in corpus order. The export below writes a separate local copy of the report.

```bash
(
export PYTHONPATH=/tmp/r1-timing.DRR1XM/lib HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=""
export TOKENIZERS_PARALLELISM=false OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
nice -n 10 .venv/bin/python -m experiments.eml_lm_scaling.r1_q14_model /tmp/r1-timing.DRR1XM/model --pairs 2
nice -n 10 .venv/bin/python - <<'PY'
import json, runpy
tools = runpy.run_path("tests/test_r1_q14_model.py")
q = tools["q"]
data = json.loads((q.WORK/"progress.json").read_text())
data["summary"] = tools["summarize"](data)
q.study.save(q.WORK/"summary.json", data)
PY
source ~/.local/share/r1-direct32/20261219-timing/env
nice -n 10 .venv/bin/python -m pytest -q -p no:cacheprovider tests/test_r1_q14_model.py tests/test_r1_log_quality.py tests/test_r1_log_expanded.py
)
```
