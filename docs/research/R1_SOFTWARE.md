# Does EML accelerate software training?

On this 16-token DeepSeek-R1-Distill-Qwen-1.5B decoder block, **dense won every paired full-step trial in the randomized Radeon repeat**. The previous query-only advantage did not generalize. The best-performing change was how the GPU shared weights across positions. Dense benefited too.

## Median time in milliseconds

| Implementation | Forward | SGD step | Randomized step repeat |
|---|---:|---:|---:|
| Radeon dense, small groups | 41.76 | 146.39 | 151.54 |
| Radeon signed-log, small groups | 41.85 | 197.89 | 198.92 |
| Radeon dense, reused weights | 20.09 | 121.34 | 121.15 |
| Radeon signed-log, reused weights | 27.33 | 177.83 | 177.80 |
| Radeon dense, tiled gradients | 20.03 | **79.48** | **79.74** |
| Radeon signed-log, tiled gradients | 27.31 | **114.97** | **115.00** |
| CPU PyTorch BLAS | 46.48 | 215.03 | — |
| CPU signed-log | 1,104.09 | 3,104.90 | — |

The repeat used three warmups and 24 measurements per configuration with a seeded shuffle each round. Dense tiled steps ranged from 79.03 to 81.00 ms and EML from 114.89 to 116.74 ms. EML took 44% longer by ratio of medians. These ranges describe repeated timings on one host. They are not confidence intervals for other hardware or inputs.

The initial runs rotated order, with two timed warmups discarded and 24 recorded trials per configuration. Each trial repeated the same update from the same weights. The two gradient layouts were compared after testing the two original dispatch shapes. All six configurations ran again together in the randomized repeat. [Initial GPU measurements](r1_gpu_block.json) · [Tiled gradients](r1_gpu_tiled.json) · [Randomized repeat](r1_gpu_confirm.json) · [CPU BLAS comparison](R1_CPU_BLOCK.md)

## What changed

The first layout reused a weight across four positions in the forward pass and one for the input gradient. The second reused it across 16 and eight respectively. The final layout used an eight-way reduction and shared each weight across all 16 positions for input gradients. Weight gradients processed four output channels together. Both arithmetic paths got the same optimization choices and separate compiled shaders.

| Resident projection contractions, tiled | Dense ms | EML ms |
|---|---:|---:|
| Query forward and both gradients | 2.47 | 4.46 |
| Q, K, V forward and both gradients | 3.44 | 6.18 |
| All seven input gradients | 14.56 | 30.67 |
| All seven weight gradients | 10.98 | 23.29 |

The rows overlap and use separate submissions. They exclude the loss gradient, bias work, SGD and other block operations. The earlier [isolated query SGD test](R1_TRAINING.md) used a different shader, gradient and objective. Its apparent win is insufficient evidence for choosing EML. Input-gradient cost remains a major source of extra time.

## Controls and limits

* Real layer-zero weights and embeddings, 16 token IDs, 46,797,824 parameters, one fixed synthetic regression target, mean squared error and SGD with learning rate 0.01. CPU and GPU use the same target digest. No learning curve or model-quality claim follows.
* The GPU executes RMSNorm, rotary embeddings, causal grouped-query attention, both residuals, SwiGLU, seven projections, the loss derivative, backward pass and all 12 parameter updates. The signed-log path changes all seven projection products and their input and weight gradients. Both paths use ordinary arithmetic elsewhere, including inside attention. The GPU stores new parameters separately to allow exact repeats.
* Every tensor element in the output, input gradient, 12 parameter gradients and 12 updates was checked against a PyTorch FP64 reference before timing. Maximum relative L2 error was below 0.0001. The separate repeat checked sampled values from all 26 tensors before and after the run and required identical per-mode sample hashes.
* Timing includes submission, barriers and completion on RADV NAVI14. It excludes transfer, compilation, oracle checks, and scalar loss reporting. CPU timing includes scalar loss. Compare within device. The custom dense kernels are tuned controls, with no claim of vendor-library peak performance. Background CPU simulations were active.
* An early diagnostic changed GPU memory allocation between isolated operations. Those samples were discarded. The loader now keeps a single device-local allocation and checks its identity after submission. The randomized repeat omits phase probes entirely.

## Reproduce

Set up the [pinned checkpoint](DEEPSEEK_R1.md) under `/tmp/eml-r1`. Install the [Vulkan benchmark prerequisites](R1_BENCHMARK.md). Run from the repository root.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2
export VK_DRIVER_FILES=/usr/share/vulkan/icd.d/radeon_icd.json
hardware/r1_gpu_block/build.sh
.venv/bin/python -m hardware.r1_gpu_block.bench /tmp/block.json
.venv/bin/python -m hardware.r1_gpu_block.bench /tmp/tiled.json --tiled
.venv/bin/python -m hardware.r1_gpu_block.confirm /tmp/confirm.json
```
