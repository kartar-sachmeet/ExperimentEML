# CPU training on DeepSeek-R1-Distill-Qwen-1.5B projections

The [complete decoder-block comparison](R1_SOFTWARE.md) supersedes these isolated measurements for evaluating training speed.

Signed-log EML took **4.71–5.24× the time of matched dense loops** per SGD
step on one Intel Core i9-9980HK CPU thread. Both gradient contractions cost
more with EML. The largest slowdown within the query step was the weight
gradient, which rose from 6.78 to 44.71 ms.

These are independent layer-zero projection updates on 16 positions. The
checkpoint weights, biases and normalized embeddings are real. The regression
targets are synthetic. This measures local training arithmetic and says
nothing about language modeling quality or end-to-end fine-tuning throughput.

## Median wall time in milliseconds

| Projection | FP32 path | Forward | Loss and G | dX | dW | Backward | SGD | Step |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Q | Matched dense | 11.41 | 0.10 | 11.45 | 6.78 | 17.94 | 2.77 | 32.58 |
| Q | Signed-log | 52.59 | 0.17 | 50.56 | 44.71 | 97.45 | 3.03 | 153.55 |
| Q | NumPy BLAS | 2.77 | 0.10 | 2.15 | 2.28 | 4.48 | 2.78 | 10.18 |
| K | Matched dense | 1.47 | 0.04 | 1.35 | 1.00 | 2.30 | 0.34 | 4.20 |
| K | Signed-log | 7.28 | 0.10 | 6.60 | 6.85 | 13.35 | 0.40 | 21.18 |
| K | NumPy BLAS | 0.45 | 0.04 | 0.35 | 0.36 | 0.71 | 0.34 | 1.54 |
| V | Matched dense | 1.44 | 0.03 | 1.26 | 1.06 | 2.30 | 0.32 | 4.14 |
| V | Signed-log | 7.44 | 0.09 | 6.86 | 6.57 | 13.72 | 0.40 | 21.67 |
| V | NumPy BLAS | 0.44 | 0.04 | 0.34 | 0.36 | 0.72 | 0.28 | 1.46 |

Each path warmed up once on a disposable copy. Nine measured steps rotated
execution order, carrying separate weights forward from identical initial
values. Backward spans dX and dW. Step spans the whole computation from input
preparation through the in-place update, including intermediate allocation and
Python dispatch. Each column has its own median. Compilation, loading, RMSNorm,
target generation and reference checks are outside the timer.
[Raw samples and tensor hashes](r1_training.json) include the token IDs from
the [inference benchmark](../../hardware/r1_benchmark/bench.py). The embedding
hash covers only those rows in order.

## Workload and arithmetic

Layer-zero input RMSNorm uses epsilon 1e-6. X is 16 × 1536, W is 1536 × 1536
for Q and 256 × 1536 for K and V. The batch stays fixed. NumPy's default
generator seeded with 42 draws standard normal FP32 targets T in Q, K, V order.
Only W is trainable. Bias b stays fixed and dX measures the gradient that would
flow to the previous layer.

```
Y = X Wᵀ + b
L = sum((Y - T)²) / (2 × 16)
G = (Y - T) / 16
dX = G W
dW = Gᵀ X
W ← W - 0.01 dW
```

The [native kernels](../../hardware/r1_training/kernel.cpp) share loop order
and SIMD directives. Dense uses ordinary products. For all three contractions
EML adds base-two log magnitudes, applies exp2 to each sum and restores the
product sign from both operands. Zero maps to a sentinel of −1e20. Reductions,
bias, loss and SGD use ordinary FP32 arithmetic. Forward includes fresh X and
W encoding every step. Loss and G includes encoding G. Backward reuses these
logs before W changes. The BLAS baseline and FP64 checks run separately.
A test perturbs just the logs to detect dense substitution in any contraction.

## Numerical checks

An independent FP64 trajectory starts from the same FP32 inputs. Every step
checks Y, dX, dW, loss and updated W for each path against that trajectory.
Nonfinite errors or relative L2 errors above 1e-4 fail the run. The JSON also
records worst absolute errors. Loss below is measured before updates 1 and 9.

| EML | Loss 1 → 9 | Worst relative Y | dX | dW | Updated W |
|---|---:|---:|---:|---:|---:|
| Q | 65,788 → 7,575 | 2.33e-7 | 8.27e-7 | 3.84e-7 | 7.92e-8 |
| K | 1,174,448 → 183,407 | 2.77e-7 | 2.62e-7 | 5.61e-7 | 1.31e-7 |
| V | 149.47 → 76.75 | 3.33e-7 | 3.94e-7 | 6.96e-7 | 7.67e-8 |

## Reproduce locally

Run from the repository root with GCC and the local BF16 checkpoint at
`/tmp/eml-r1/model.safetensors`. The [driver](../../hardware/r1_training/bench.py)
builds a temporary library and rewrites the adjacent JSON. Tests use small
synthetic tensors and the saved report, so they also run without the checkpoint.

```bash
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
.venv/bin/python -B -m hardware.r1_training.bench
.venv/bin/python -B -m pytest -p no:cacheprovider -q tests/test_r1_training.py
```

## Radeon training measurements

Two runs on RADV NAVI14 used the same projection weights, targets, activations and nine SGD updates as the CPU experiment. The [first run](r1_radeon.json) and [repeat](r1_radeon_repeat.json) include every sample. Each entry below gives the median duration of a GPU update in milliseconds.

| Projection | Dense 1 | EML 1 | Dense 2 | EML 2 |
|---|---:|---:|---:|---:|
| Q | 22.972 | 11.442 | 16.199 | 11.562 |
| K | 3.902 | 3.836 | 3.881 | 3.835 |
| V | 3.885 | 3.827 | 3.892 | 3.823 |

The query projection used 29–50% less time with EML. The dense median varied substantially, and the 1–2% differences on K and V are too small to call a reliable advantage. The custom dense shader is a matched control. A tuned GPU training library could be faster. Background simulation was active. These measurements cannot establish a general training advantage.

Each path uses FP32 weights, two warmups, alternating order and three GPU dispatches. The first computes the forward projection and loss gradient with four positions sharing weight loads. The second computes the input gradient. The third computes the weight gradient and updates weights. EML replaces the three tensor contractions with signed-log arithmetic. Loss scaling and SGD use ordinary arithmetic. The timer includes submission and waiting. CPU upload, readback and scalar loss diagnostics are excluded. Therefore the GPU timer differs from the CPU step timer. Loss fell on every measured step. The maximum relative error across all checks against FP64 was below 9.1e-7.

Run from the project root with the same prerequisites as the [inference kernels](R1_BENCHMARK.md).

```bash
bash hardware/r1_benchmark/build.sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export VK_DRIVER_FILES=/usr/share/vulkan/icd.d/radeon_icd.json
.venv/bin/python -m hardware.r1_training.radeon /tmp/r1-radeon.json
```
