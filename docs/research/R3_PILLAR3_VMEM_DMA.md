# R3 Pillar 3: Software-Managed VMEM + Async DMA with On-the-Fly Zero-Multiplier MX-Log4 → Log8 Unpacking — Primary Baseline: OCP FP8 E4M3

- **RTL:** [`hardware/r3_tpu_dma/dma_vmem.sv`](../../hardware/r3_tpu_dma/dma_vmem.sv) (`r3_mxlog4_lane`, `r3_dma_unpack16`, `r3_dma_mxu_top`)
- **Self-checking zero-bubble end-to-end testbench:** [`hardware/r3_tpu_dma/tb_dma_mxu.sv`](../../hardware/r3_tpu_dma/tb_dma_mxu.sv)
- **Reproducible Nangate45 Docker flow:** [`hardware/r3_tpu_dma/run_pillar3.sh`](../../hardware/r3_tpu_dma/run_pillar3.sh)
- **Machine-readable results:** [`R3_PILLAR3_VMEM_DMA.json`](R3_PILLAR3_VMEM_DMA.json)
- **Tests:** [`tests/test_r3_pillar3_dma.py`](../../tests/test_r3_pillar3_dma.py)

## Why This Solves R2's #1 Bottleneck

In R2 (`R2_SILICON_ARCHITECTURE.md` & `R2_MULTI_CHIP_FABRIC.md`), **HBM reads accounted for 67% of total 70B TP8 energy (`569 / 844 mJ/token`)**, and R2's 2-byte `k2` format lost to 1-byte `FP8/INT8` at $B \ge 4$ purely because of extra DRAM traffic.

`r3_dma_unpack16` streams **Microscaled Log4 (`MX-Log4-G32`: `0.53125 B/weight` = `-46.9%` HBM weight bytes vs `OCP FP8 E4M3`)** and unpacks 16 weights/clock directly into Pillar 1's ping-pong Log8 MXU using **zero multipliers** (7-bit integer exponent addition + programmable octave shift).

## Measured Nangate45 Hardware Cost (`r3_dma_unpack16`, 16 Parallel Lanes)

| Metric (Nangate45, Zero-Mul Asserted) | Measured Value | Relative to 16×16 MXU (`0.2243 mm²`) |
|---|---:|---:|
| **Mapped Area** | **`0.002439 mm²` (`2,438.7 µm²`)** | **`1.09%`** (`0.017%` of a `128×128` MXU) |
| **Critical Path / Max Freq** | **`0.5547 ns` / `1,802.8 MHz`** | **`+9.4048 ns` slack @ 10 ns** |
| **Vectorless Power / Leakage** | **`0.2804 mW` / `0.0542 mW`** | **`0.86%`** of MXU power |
| **End-to-End Icarus Verification** | **512/512 outputs, `0` differing bits** | `MX4 (128B) + RAW8 (256B) = 384B` HBM fetched, **0 bubbles** |

## Quantization SQNR Benchmark vs Real `OCP FP8 E4M3` & `OCP MXFP4 (E2M1)` (Group Size `G = 32`)

| Weight Distribution | `OCP FP8 E4M3` (1.00 B) | **`Log8` (1.00 B)** | `Log8` vs `FP8` | `OCP MXFP4` (0.531 B) | **`MX-Log4-G32` (0.531 B)** | `MX-Log4` vs `MXFP4` |
|---|---:|---:|---:|---:|---:|---:|
| Gaussian $\mathcal{N}(0, 1)$ | `31.13 dB` | **`31.54 dB`** | **`+0.41 dB`** | `18.98 dB` | **`20.04 dB`** | **`+1.06 dB`** |
| **Heavy-Tailed Student-$t_4$ (LLM-like)** | `31.08 dB` | **`31.80 dB`** | **`+0.72 dB`** | `19.37 dB` | `18.67 dB` | `-0.70 dB` |

- **1-byte win:** `Log8` beats `OCP FP8 E4M3` on **both** Gaussian (`+0.41 dB`) and heavy-tailed LLM-like (`+0.72 dB`) SQNR while also winning on Nangate45 area (`-15.6%`), Fmax (`+21.4%`), and power (`-24.8%`).
- **4-bit trade-off (honest):** `MX-Log4-G32` beats `OCP MXFP4` by **`+1.06 dB`** on Gaussian weights and uses zero multipliers to unpack, while `OCP MXFP4` edges out our 4-step `MX-Log4` by `0.70 dB` on heavy-tailed $t_4$ weights (a future `step = 0.75` oct option could close that gap).

## Modeled Full-System Energy Impact vs `OCP FP8 E4M3` (HBM2 + 45 nm SRAM, Conservative Equal-Compute Floor)

| Workload | R2 `k2` (`mJ/tok`) | **`FP8 E4M3` (`mJ/tok`)** | `BF16` (`mJ/tok`) | **R3 `MX-Log4` DMA + MXU** | **vs `FP8 E4M3`** | **vs `BF16`** |
|---|---:|---:|---:|---:|---:|---:|
| DeepSeek-1.5B, `B = 1` | `64.44` | `65.63` | `122.76` | **`42.65`** | **`-35.02%`** | **`-65.26%`** |
| DeepSeek-1.5B, `B = 4` | `18.07` | `17.92` | `33.13` | **`12.17`** | **`-32.06%`** | **`-63.26%`** |
| DeepSeek-1.5B, `B = 16` | `8.48` | `8.33` | `13.99` | **`6.53`** | **`-21.58%`** | **`-53.29%`** |
| DeepSeek-1.5B, `B = 32` | `6.89` | `6.73` | `10.80` | **`5.59`** | **`-16.93%`** | **`-48.20%`** |
| **Llama-3 70B TP8, `B = 4`** | `844.50` | `858.19` | `1,543.62` | **`593.71`** | **`-30.82%`** | **`-61.54%`** |

*(Strictly conservative: ignores the additional `-24.8%` MXU logic power advantage of `Log8` over `FP8 E4M3` measured in Pillar 1!)*
