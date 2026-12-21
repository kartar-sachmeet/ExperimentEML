# DeepSeek R1 Distill inference on the local CPU and Radeon

## Complete five-token prompt

For `2+3=` including the initial special token, dense took 0.606 seconds and signed-log EML took 8.106 seconds to compute the next logits. EML took 13.4× as long. Both selected `5`. The maximum absolute logit gap was 9.32e-13.

Both paths use the pinned [R1 Distill Qwen 1.5B checkpoint](DEEPSEEK_R1.md) in float64, six threads on an Intel Core i9-9980HK, and the same forward function. Only the dot implementation changes. The signed-log path evaluates exponentials for individual products. The median covers three alternating-order measurements after a warmup per path. Timings exclude checkpoint loading, compilation and tokenization. [CPU samples](r1_cpu_timing.json)

## Projection kernels

Median milliseconds per call for real layer-zero weights and activations, FP32. Q and K denote attention query and key projections. The gate is the larger feed-forward projection. Positions represent one vector or a batch of 16. Each row uses a matching dense loop and signed-log kernel on the same device.

| Projection | Positions | CPU dense | CPU cached | Radeon dense | Radeon online | Radeon cached |
|---|---:|---:|---:|---:|---:|---:|
| Q | 1 | 0.651 | 2.666 | 0.795 | 0.808 | 1.573 |
| Q | 16 | 3.431 | 37.728 | 6.738 | 5.882 | 5.098 |
| K | 1 | 0.087 | 0.410 | 0.567 | 0.589 | 0.433 |
| K | 16 | 0.476 | 6.499 | 1.336 | 1.363 | 2.688 |
| Gate | 1 | 4.244 | 15.310 | 3.248 | 3.241 | 6.496 |
| Gate | 16 | 22.693 | 219.435 | 17.526 | 17.711 | 24.584 |

The CPU kernels use one thread. [Raw samples](r1_benchmark.json) also include OpenBLAS, online CPU conversion and log preparation. Each kernel ran six warmups then 27 timed calls in rotating order. All outputs passed a relative L2 error threshold of 0.0001 against float64.

The AMD Radeon Graphics device (RADV NAVI14) ran custom Vulkan compute shaders. Measurements include submission, activation conversion for signed-log modes and waiting for completion. Upload, readback and preparing cached weights are excluded. Online mode computes weight logs inside the shader. Cached mode reads both original weights for signs and precomputed logs, adding memory traffic. The [packed FPGA path](R1_HBM.md) uses a different representation.

Cached EML saved 24% on Q at 16 positions and cost twice as much time on the one-position gate. Online EML was close to dense on the gate. These six shapes cannot establish a complete GPU model speedup or predict performance against tuned vendor libraries. The experiments measure inference only. Training, backward passes, FPGA speed and power remain unmeasured here.

## Reproduce

Use the local checkpoint, Python environment, OpenBLAS, GCC, Rust, glslc and a discrete AMD Vulkan device. Adjust the ICD path for the host.

```bash
.venv/bin/python -m experiments.eml_lm_scaling.r1_cpu_timing /tmp/eml-r1 /tmp/cpu.json
bash hardware/r1_benchmark/build.sh
VK_DRIVER_FILES=/usr/share/vulkan/icd.d/radeon_icd.json R1_MODEL=/tmp/eml-r1 R1_RESULT=/tmp/bench.json \
  .venv/bin/python hardware/r1_benchmark/bench.py --gpu
```

## Follow-up with packed BF16 weights

The checkpoint already stores 16 bits per weight. Keeping that representation through the GPU load halves the weight payload relative to expanding weights to FP32. Each shader extracts the original BF16 bits and computes in FP32. No additional weight quantization is involved. The benchmark allocates all representations together so each dispatch can choose its input. The payload savings describe the active array, not measured bus traffic or total allocated VRAM.

The [paired Radeon run](r1_packed.json) used the same six shapes, six warmups and 27 rotated calls per mode. Medians in milliseconds include activation conversion for EML. Compare within this run because the shader and mode order changed.

| Projection | Positions | Online EML, FP32 storage | Online EML, BF16 storage | Dense, BF16 storage |
|---|---:|---:|---:|---:|
| Q | 1 | 0.825 | 0.518 | 0.495 |
| Q | 16 | 6.087 | 2.652 | 2.381 |
| K | 1 | 0.620 | 0.257 | 0.243 |
| K | 16 | 1.295 | 0.722 | 0.687 |
| Gate | 1 | 3.241 | 1.824 | 1.773 |
| Gate | 16 | 17.737 | 13.966 | 12.122 |

Packing reduced online EML latency by 21–59%. Applying the same change to dense left EML 2.9–15.2% slower in all six comparisons. This supports keeping the packed representation and computing weight logs on demand on this GPU. It does not isolate the cost of memory bandwidth from caching, shader scheduling or instruction mix. No tuned vendor GEMM or complete GPU decode is included. The command above now produces all five variants. [Projection training](R1_TRAINING.md) is a separate experiment.
