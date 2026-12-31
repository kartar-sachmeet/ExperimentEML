# R3 Pillar 1: TPU-Style 2D Weight-Stationary Zero-Multiplier Log8 Systolic Array (MXU) — Primary Baseline: OCP FP8 E4M3

- **RTL:** [`hardware/r3_tpu_mxu/mxu.sv`](../../hardware/r3_tpu_mxu/mxu.sv) (`Log8`, real `OCP FP8 E4M3`, `INT8`, `BF16`)
- **Self-checking zero-bubble testbench:** [`hardware/r3_tpu_mxu/tb_mxu.sv`](../../hardware/r3_tpu_mxu/tb_mxu.sv)
- **Reproducible Nangate45 Docker flow:** [`hardware/r3_tpu_mxu/run_pillar1.sh`](../../hardware/r3_tpu_mxu/run_pillar1.sh)
- **Machine-readable results:** [`R3_PILLAR1_SYSTOLIC_MXU.json`](R3_PILLAR1_SYSTOLIC_MXU.json)
- **Tests:** [`tests/test_r3_pillar1_mxu.py`](../../tests/test_r3_pillar1_mxu.py)

## Key Architectural Shift (R2 Broadcast Tile → R3 TPU Systolic MXU)

1. **Nearest-neighbor systolic dataflow (fanout = 1 on all activation and partial-sum datapaths):** Replaces R2's 64-way activation broadcast (`hardware/r2_tile/tile.sv`) with strictly registered West→East activation forwarding and North→South 32-bit exact signed Q14 partial-sum accumulation.
2. **Ping-pong double-buffered stationary weights (`w_bank0` / `w_bank1`):** Each PE stores two stationary weight registers selected by a 1-bit systolic `w_sel` wavefront travelling alongside `a_in`, achieving **100% zero-bubble back-to-back tile execution whenever $B \ge N$**.
3. **Zero inferred multipliers (`Log8`) vs Real Synthesized OCP FP8 E4M3:** Yosys `select -assert-none t:$mul t:$macc` passes strictly on the full `16×16` (256-PE) Log8 MXU. All four formats (`Log8`, `FP8 E4M3` with full normal + subnormal support, `INT8`, `BF16`) pass **512/512 zero-bubble Tile 0 → Tile 1 outputs with `0` differing bits** in Icarus Verilog.

## Measured Nangate45 Synthesis & OpenSTA Comparison (`16×16 = 256` PEs)

Synthesized with pinned Nangate45 Liberty (`/p/cells.lib`, SHA-256 `8d540a4d...`) in `ghcr.io/librelane/librelane:3.0.17` (`yosys` + `abc -D 1000` + OpenSTA `10 ns` clock, pre-layout zero-wireload timing & vectorless power):

| Design (`256` PEs, Nangate45) | Mapped Area (`mm²`) | Per-PE (`µm²`) | Critical Path (`ns`) | Max Freq (`MHz`) | Slack @ 10 ns (`ns`) | Vectorless Power (`mW`) | Leakage (`mW`) | Data Fanout |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **R3 Log8 MXU (Zero-Mul, Ping-Pong)** | **`0.224308`** | **`876.2`** | **`1.5956`** | **`626.72`** | **`+8.3657`** | **`32.71`** | **`5.19`** | **`1`** |
| **R3 OCP FP8 E4M3 MXU (Primary Baseline)** | **`0.265847`** | **`1,038.5`** | **`1.9363`** | **`516.45`** | **`+8.0219`** | **`43.52`** | **`6.14`** | **`1`** |
| *R3 INT8 MXU (secondary ref)* | *`0.360024`* | *`1,406.3`* | *`1.5239`* | *`656.21`* | *`+8.4450`* | *`47.38`* | *`8.10`* | *`1`* |
| *R3 BF16 MXU (secondary ref)* | *`0.364450`* | *`1,423.6`* | *`2.1632`* | *`462.28`* | *`+7.8025`* | *`35.08`* | *`8.20`* | *`1`* |
| *R2 Log8 Broadcast Tile (64×4 ref)* | *`0.245921`* | *`960.6`* | *~`4.48`* | *~`223`* | *`+5.5178`* | *`30.33` (VCD)* | *`5.73`* | *`64`* |

### Headline Comparison vs Primary Baseline (`OCP FP8 E4M3`)
- **Dominates real `FP8 E4M3` on every PPA metric simultaneously:**
  - **`-15.63%` smaller area** (`0.2243` vs `0.2658 mm²`),
  - **`+21.35%` higher Fmax** (`626.72` vs `516.45 MHz`, because `FP8 E4M3` pays both a `4×4` mantissa multiplier *and* a bidirectional exponent barrel shifter in its critical path),
  - **`-24.84%` lower vectorless total power** (`32.71` vs `43.52 mW`),
  - **`-15.55%` lower leakage** (`5.19` vs `6.14 mW`),
  - **Higher quantization SQNR than `FP8 E4M3`** on both Gaussian (`+0.41 dB`) and heavy-tailed LLM-like weights (`+0.72 dB`, see Pillar 3)!
- **Also beats R2's own Log8 broadcast tile (`-8.79%` area)** while adding ping-pong double-buffered shadow weights and cutting SRAM weight rereads by **`4×–16×`** for $B = 16\text{–}64$.
