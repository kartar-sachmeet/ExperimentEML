# Decision 3A Part 1 · Radeon Gaussian preview

21 December 2026 · Local empirical comparison on base `0a42dda`.

**STOP the standalone renderer.** The [portfolio test](../../EML-based%20Products/COMMERCIAL_PORTFOLIO.md#3-graphics--what-the-speedups-mean) requires a faster preview at comparable quality. Even the settings that give up quality failed to win. We did not test the selector inside a conventional engine, so a pruning-only product remains unproven. Reopen only with an end-to-end win against a direct implementation with the same quality and memory constraints. We have no customer workload, acceptance thresholds or evidence of willingness to pay.

## Results

[All 380 frame pairs](../../experiments/graphics_results/killtest_scale.json) at 64 × 64 except the last row, which is 160 × 90. Times are p95 milliseconds. The final column gives peak host RSS in MiB for direct / EML. A denotes adaptive 0.01. The numeric modes are fixed caps.

| Scene | N | Mode | Direct | EML | RGB dB | Worst | Flicker | RSS |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| field | 32 | A | 2.022 | 75.120 | 70.87 | 0.0088482 | 0.0003464 | 90.5 / 82.5 |
| field | 32 | 5 | 2.262 | 67.844 | 63.40 | 0.033173 | 0.0007442 | 90.6 / 72.3 |
| field | 32 | 12 | 2.906 | 117.118 | 109.78 | 4.8667e-05 | 5.587e-06 | 90.5 / 83.4 |
| field | 256 | 5 | 4.555 | 64.406 | 10.94 | 1 | 0.1974 | 90.8 / 72.0 |
| field | 256 | 12 | 1.302 | 108.074 | 10.74 | 1 | 0.1951 | 90.0 / 83.1 |
| field | 1024 | 5 | 3.607 | 68.606 | 10.59 | 1 | 0.2681 | 89.3 / 71.2 |
| field | 1024 | 12 | 3.979 | 128.917 | 10.42 | 1 | 0.2685 | 90.4 / 83.4 |
| field | 4096 | 5 | 7.957 | 126.363 | 10.58 | 1 | 0.3047 | 90.6 / 72.6 |
| field | 4096 | 12 | 7.144 | 164.787 | 10.43 | 1 | 0.306 | 90.7 / 83.7 |
| clusters | 32 | A | 1.255 | 116.720 | 66.70 | 0.0093806 | 0.0006265 | 90.7 / 87.1 |
| clusters | 32 | 5 | 1.771 | 58.797 | 41.94 | 0.13366 | 0.006876 | 90.6 / 72.2 |
| clusters | 32 | 12 | 1.175 | 105.775 | 85.14 | 0.0050615 | 6.63e-05 | 90.7 / 83.5 |
| clusters | 256 | 5 | 5.783 | 54.475 | 12.09 | 1 | 0.1874 | 90.7 / 72.8 |
| clusters | 256 | 12 | 8.545 | 109.569 | 11.91 | 1 | 0.1882 | 90.6 / 83.7 |
| clusters | 1024 | 5 | 10.033 | 66.672 | 13.92 | 1 | 0.2096 | 90.9 / 72.8 |
| clusters | 1024 | 12 | 10.687 | 113.208 | 13.80 | 1 | 0.2095 | 90.8 / 83.8 |
| clusters | 4096 | 5 | 22.127 | 96.159 | 14.32 | 1 | 0.2287 | 90.7 / 72.9 |
| clusters | 4096 | 12 | 20.068 | 134.296 | 14.12 | 1 | 0.2328 | 91.3 / 83.9 |
| field 160 × 90 | 4096 | 5 | 7.447 | 272.229 | 10.59 | 1 | 0.3051 | 92.1 / 92.2 |

At [1920 × 1080 with 4,096 field primitives](../../experiments/graphics_results/killtest_hd.json), direct took **699.314 and 824.464 ms**. EML cap 5 took **34962.069 and 37040.486 ms**. Peak host RSS was 288.2 and 1330.1 MiB respectively. RGB PSNR was 10.711 dB, worst error 1.00000000 and residual change RMS 0.333196. These two frames only check scaling.

Direct had lower p95 in every trajectory. Even the best median paired direct/EML ratio was 0.2194×, below parity at 1×. Adaptive kept worst errors below 0.01 on both 32-primitive scenes and used less host RSS. At larger counts the worst errors rounded to 1.0 and increasing the cap to 12 did little to restore quality.

## Why the quality loss matters

The [independent NumPy FP64 check](../../experiments/graphics_results/killtest_oracle.json) uses a 13 × 9 grid at the first camera pose for both scenes at all four counts. The direct shader agreed with all visible hits to within 0.00000792 maximum channel error. On the 256-primitive field, applying only the strongest-five rule to the oracle cost 0.05327 worst error. Relative to that capped oracle, native CPU FP64 differed by 0.00000230 and Vulkan FP32 by 0.99999749. Even CPU FP64 had errors above 0.98 at 1,024 and 4,096. Native padding has finite optical depth (at most 0.0000272 for 32 empty slots), far too small to explain these errors. The native path fails on these sharper inputs beyond the loss from selection alone. The failing operation has not been isolated. Check intermediate circuit ranges before attributing this to any driver or specific arithmetic operation.

## What was compared

- The [harness](../../experiments/benchmark_graphics_killtest.py) calls the existing Rust release build through the Exp 3 Python binding. Vulkan FP32 SFU evaluates the EML circuit after native CPU selection and packing. Adaptive tolerance 0.01 chooses 5, 12 or 32 and only supports N = 32. Fixed caps 5 and 12 select by optical depth at every N. The native code is unchanged.
- The independent [OpenGL compute shader](../../experiments/graphics_direct.comp) casts one ray per pixel in FP32. It scans every primitive, sorts every surviving hit by depth and composites front to back. Overflow above 256 hits fails the run. Both implementations use the same pixel centers, FOV 0.58 on each axis, normalized light, visibility cutoff (depth above −2 and squared perpendicular distance times sharpness ≤ 28), analytic line integral, Beer–Lambert transmittance, softplus albedo, diffuse and specular terms and exponential tone map. Channel four is transmittance. The reference retains the common visibility filter. It has no top-k approximation.
- Both workers verify NAVI14. Direct uses Mesa radeonsi through EGL and EML uses RADV Vulkan on the same discrete Radeon, Mesa 26.3.1. This measures complete implementations including different driver paths. Host is an Intel Core i9-9980HK, eight cores and 16 threads, 62 GiB visible RAM. ROCm enumerated gfx1012. Native GPU discovery reported CUDA unavailable with missing libcuda.so.1. No ROCm, CUDA or cloud execution.
- Two new fixtures use independent seeds, a uniform field and six clusters. Each count draws a new configuration. Sharpness scales with N to shrink projected area, with density adjusted for stable on-axis optical depth. This changes numerical range as well as count. Results cannot isolate count alone. The camera translates on an ellipse with a depth oscillation and fixed orientation.
- Each case starts fresh workers. Two warmups precede 20 matched poses with alternating AB/BA order. Each timer starts with scene and camera in host memory and ends with a host float64 image. It includes conversion, filtering, sorting, packing, allocations, uploads, execution, synchronization and readback. It excludes context initialization, scene generation, interprocess communication, validation and scoring. RSS is the per-worker Linux high water mark including runtime, warmup and prior frame serialization. GPU VRAM peaks were not measured.
- p95 uses linear interpolation. Paired speedup is median(direct ms / EML ms). PSNR uses unit peak over pooled RGB MSE. Worst error covers every pixel, frame and channel. Flicker is RMS of the change in the four-channel signed residual between successive frames at fixed screen coordinates. It subtracts reference motion but does not track surfaces. One local trajectory per case gives descriptive timings subject to desktop contention.
- HD is a separate scaling check with one warmup and two opposite poses, each arm leading once. Initial runs with a full-size direct output buffer lost the GPU context at both 4,096 and 32 primitives. The cause is unresolved. The final shader reuses an eight-row buffer at HD and includes each synchronized readback in the timer. The JSON percentile for two frames is descriptive only. Neither that percentile nor one temporal difference establishes sustained HD behavior.

## Reproduce

From the repository root on the same Linux Radeon setup with the project environment (Python 3.13, NumPy 2.5.3), use a temporary dependency directory.

```bash
cargo build --release --lib --manifest-path eml-core-rs/Cargo.toml
deps=$(mktemp -d)
uv pip install --target "$deps" moderngl==5.13.0 glcontext==3.3.0
export PYTHONPATH=".:$deps" OPENBLAS_NUM_THREADS=1 DRI_PRIME=1
export VK_DRIVER_FILES=/usr/share/vulkan/icd.d/radeon_icd.json
.venv/bin/python -m experiments.benchmark_graphics_killtest --output /tmp/scale.json
.venv/bin/python -m experiments.benchmark_graphics_killtest --suite hd --output /tmp/hd.json
.venv/bin/python tests/test_graphics_killtest.py > /tmp/oracle.json
GRAPHICS_ORACLE=1 .venv/bin/python -m pytest -q tests/test_graphics*.py tests/test_adaptive_rtx.py tests/test_continuous_emlrs.py
```
