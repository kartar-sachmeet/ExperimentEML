# R3 Pillar 5: TPU-Style Lightweight SparseCore for DeepSeek-V3 MoE Routing — Primary Baseline: OCP FP8 E4M3

- **RTL:** [`hardware/r3_tpu_sparsecore/sparsecore.sv`](../../hardware/r3_tpu_sparsecore/sparsecore.sv) (`r3_moe_topk8` + `r3_sparsecore`)
- **Self-checking Zipf-skewed testbench:** [`hardware/r3_tpu_sparsecore/tb_sparsecore.sv`](../../hardware/r3_tpu_sparsecore/tb_sparsecore.sv)
- **Reproducible Nangate45 Docker flow:** [`hardware/r3_tpu_sparsecore/run_pillar5.sh`](../../hardware/r3_tpu_sparsecore/run_pillar5.sh)
- **Machine-readable results:** [`R3_PILLAR5_SPARSECORE_MOE.json`](R3_PILLAR5_SPARSECORE_MOE.json)
- **Tests:** [`tests/test_r3_pillar5_sparsecore.py`](../../tests/test_r3_pillar5_sparsecore.py)

## Architecture

`r3_sparsecore` offloads irregular Mixture-of-Experts routing and scatter/gather bin-packing from Pillar 1's dense Log8 MXU, using **zero multipliers** (`select -assert-none t:$mul t:$macc`):
1. **`r3_moe_topk8`:** Streaming 8-slot hardware priority insertion sorter for DeepSeek-V3's `256` routed experts (`16`-bit signed router logits, `8`-bit expert IDs, strict deterministic lowest-ID tie-breaking).
2. **Overlapped Descriptor Emission + 16-Chip EP Bin-Packer:** Latches each token's top-8 snapshot on `commit_tok` so sorting token $t+1$ immediately overlaps emitting token $t$'s 8 scatter-DMA descriptors (`desc_dst_chip`, contiguous `desc_dense_slot`, capacity-guard `desc_dropped`, and live `max_chip_load` skew telemetry).

## Measured Nangate45 Silicon Cost (`r3_sparsecore`)

| Metric (Nangate45, Zero-Mul Asserted) | Measured Value |
|---|---:|
| **Mapped Area** | **`0.004378 mm²` (`4,377.8 µm²`)** (`1.95%` of `16×16` MXU; **`0.030%`** of `128×128` MXU) |
| **Critical Path / Max Freq** | **`1.0609 ns` / `942.60 MHz`** (`+8.8967 ns` slack @ 10 ns) |
| **Vectorless Power / Leakage** | **`0.4919 mW` / `0.0950 mW`** |
| **32-Token Zipf-Skewed MoE Verification** | **256/256 top-8 descriptors + 16-chip histogram + 71 skew-drops: `0` differing bits** |
| **Per-Layer Hidden Routing Time (`B = 32`)** | **`8.96 µs/layer`** (100% hidden behind shared-expert/attention compute) |

## DeepSeek-V3 671B EP16 (`B = 32`, `1.2 TB/s` HBM3) vs `OCP FP8 E4M3` Baseline

| Routing Zipf Skew (`s`) | Hottest Chip Active Experts (of 16) | Token Skew Ratio | `OCP FP8 E4M3` No-SC (`ms/step` / `tok/s`) | **R3 SparseCore + MX-Log4 + 2D ICI (`ms/step` / `tok/s`)** | **Speedup vs `FP8 E4M3`** |
|---:|---:|---:|---:|---:|---:|
| `0.0` (balanced) | `13.75` | `1.52×` | `32.97 ms` / `970.7` | **`15.64 ms` / `2,046.0`** | **`2.11×`** |
| `0.5` (moderate) | `15.32` | `3.39×` | `36.38 ms` / `879.7` | **`17.48 ms` / `1,831.0`** | **`2.08×`** |
| `0.8` (heavy) | `15.78` | `5.96×` | `37.41 ms` / `855.4` | **`18.06 ms` / `1,771.7`** | **`2.07×`** |
| `1.0` (extreme) | `15.95` | `7.80×` | `37.84 ms` / `845.8` | **`18.31 ms` / `1,747.3`** | **`2.07×`** |
