# DeepSeek-R1-Distill-Qwen-1.5B layer zero on CPU

Signed-log took **14.44× as long** per step by ratio of medians.
Step times ranged from 204 to 228 ms for BLAS and 3,071 to 3,260 ms
for signed-log. Backward accounted for most of the extra time.

| Median ms | Forward with loss | Backward | SGD | Whole step |
|---|---:|---:|---:|---:|
| PyTorch BLAS | 46.48 | 138.88 | 28.68 | 215.03 |
| Signed-log | 1,104.09 | 1,968.08 | 33.29 | 3,104.90 |

## Workload

One sequence of 16 pretrained embedding rows enters the Transformers Qwen2
decoder layer. The local BF16 checkpoint supplies all 46,797,824 layer
parameters, converted to FP32. Both paths run two RMSNorms, RoPE at positions
0–15, eager causal attention with 12 query and 2 KV heads of width 128,
both residuals and a SiLU-gated MLP. Hidden width is 1,536 and intermediate
width is 8,960. Plain SGD at 0.01 updates all seven projection matrices,
three Q/K/V biases and two norm scales.

MSE averages over 24,576 output elements against a fixed synthetic standard
normal target (CPU seed 42). Each trial resets to the same checkpoint. This
measures one local update. It excludes embedding training, the remaining 27
layers, final norm, language head and token prediction. It gives no evidence
about convergence or language quality.

## Arithmetic

The baseline uses PyTorch FP32 linear layers and native autograd with Intel
MKL. The alternate path replaces Q, K, V, O, gate, up and down with a custom
autograd function calling the [CPU kernel](../../hardware/r1_training/kernel.cpp).
Every projection uses signed-log products for `X Wᵀ`, `G W` and `Gᵀ X`,
where G is the incoming gradient. Magnitudes use exp2 of summed log2
magnitudes with signs restored and zeros encoded by an underflow sentinel.
Sums remain FP32. Backward reuses forward logs of X and W and encodes G.
It approximates the ordinary linear backward equations without differentiating
through rounding.

Attention scores and probability-value products, bias reductions, norms,
rotations, softmax, gating, residuals, loss and SGD use regular PyTorch
arithmetic. The comparison includes differences in memory traffic, SIMD
math, reduction order and dispatch. It cannot isolate the cost of a single
product or predict custom hardware performance.

## Measurement and checks

One CPU thread on an Intel Core i9-9980HK, one warmup per path, then six
pairs alternating which path runs first. Wall time includes RoPE, forward,
loss, backward, in-place SGD, allocations inside the step and log encoding.
Loading, compilation, mask and position setup, resetting weights and
gradients, input cloning, reference work and hashing are outside the timer.
Each column uses its own median. Scheduling and system load were uncontrolled.

A separate FP64 implementation explicitly computes norms, rotary pairs,
grouped causal attention, gated MLP, MSE, autograd gradients and SGD.
For each tensor the L2 and maximum absolute errors must each be at most
1e-7 plus 2e-4 times the corresponding reference norm (L2 or maximum magnitude).

| Relative L2 error | Block output | Input gradient | Worst parameter gradient |
|---|---:|---:|---:|
| BLAS vs FP64 | 4.46e-6 | 1.99e-5 | 5.09e-5 |
| Signed-log vs FP64 | 4.18e-6 | 1.59e-5 | 7.60e-5 |
| Signed-log vs BLAS | 3.67e-6 | 1.28e-5 | 5.57e-5 |

The query weight gradient had the largest relative error in all three
comparisons. Within each path every trial matched the warmup bit for bit
for output, loss, input gradient, all 12 parameter gradients and all 12
updated tensors. SHA-256 covers contiguous tensor bytes. Each trial digest
hashes the sorted-key JSON encoding of those 27 digests. The embedding
hash covers only the selected BF16 rows in order. Reproducibility is
specific to this build and host.

[Raw trials, errors and hashes](r1_cpu_block.json) ·
[Runner](../../hardware/r1_cpu_block/bench.py) ·
[Tests](../../tests/test_r1_cpu_block.py)

Run from the repository root with checkpoint and config in `/tmp/eml-r1`.
The benchmark overwrites the result JSON.

```bash
export OPENBLAS_NUM_THREADS=1 HF_HUB_OFFLINE=1
.venv/bin/python -B -m hardware.r1_cpu_block.bench
.venv/bin/python -B -m unittest tests.test_r1_cpu_block
```
