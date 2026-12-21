# DeepSeek-R1-Distill-Qwen-1.5B with local PE arithmetic

[Measured batches](R1_Q14_MODEL.json) · [Runner](../../experiments/eml_lm_scaling/r1_q14_model.py) · [AVX2 kernel](../../experiments/eml_lm_scaling/r1_q14_kernel.cpp) · [Checks](../../tests/test_r1_q14_model.py) · [Expanded study](R1_LOG_EXPANDED.md)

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

The [PE](../../hardware/r1_local/pe.sv) multiplies signed INT8 codes directly. For nonzero Log8 magnitudes a,b it takes k = a+b−2, selects [16384,15024,13777,12634,11585,10624,9742,8933] at k mod 8, shifts right by floor(k/8) and applies XOR sign. Both signed zeros give zero. The CPU maps zeros to exponent 127 because every exponent sum above 112 already truncates to zero. Adding packed indices places sign parity at bit 8. The 768-entry table includes both signs and the double-negative carry. The worst absolute partial sum is 8,960 × 16,384 = 146,800,640, safely inside signed 32 bits even with reordered reduction. Only after the full sum does the host convert to FP32, divide by 16,384, multiply by activation then weight scale and add FP32 bias where present. Weight conversion uses 1,024-row blocks in the integer path and the expanded runner's 4,096-row blocks for FP32.

For fixed codes INT8 has no product truncation relative to its ideal decoded dot. FP32 operand scaling, reduction order and output rounding can still change subsequent quantization decisions. Log8 also truncates small products. End-to-end differences include all these effects. The current proxy uses batches of two documents with quantized inputs throughout. Use its matched measurements here for comparisons because the expanded run used a different batch layout.

## Offline reproduction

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
