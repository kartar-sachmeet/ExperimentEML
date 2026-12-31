# R3 Pillar 2: Fused 16-Lane Zero-Multiplier Streaming VPU Epilogue (VLIW Overlapped on MXU Drain)

- **RTL:** [`hardware/r3_tpu_vpu/vpu_epilogue.sv`](../../hardware/r3_tpu_vpu/vpu_epilogue.sv) (`r3_vpu_lane` + `r3_mxu_vpu_core`)
- **Self-checking zero-bubble testbench:** [`hardware/r3_tpu_vpu/tb_mxu_vpu.sv`](../../hardware/r3_tpu_vpu/tb_mxu_vpu.sv)
- **Reproducible Nangate45 Docker flow:** [`hardware/r3_tpu_vpu/run_pillar2.sh`](../../hardware/r3_tpu_vpu/run_pillar2.sh)
- **Machine-readable results:** [`R3_PILLAR2_FUSED_VPU.json`](R3_PILLAR2_FUSED_VPU.json)
- **Tests:** [`tests/test_r3_pillar2_vpu.py`](../../tests/test_r3_pillar2_vpu.py)

## Architecture & Pipeline Optimization

`r3_mxu_vpu_core` attaches **16 parallel streaming VPU lanes** directly to the South partial-sum ports of the Pillar 1 `16×16` Log8 systolic MXU (**1 result/clock/lane = 16 fused outputs/clock**, an **`8×` drain-bandwidth increase** over R2 v2's 2-lane drain, with **zero scratchpad round-trips** and **zero serialized scalar stalls**).

Each lane is **100% multiplier-free** (verified by Yosys `select -assert-none t:$mul t:$macc` across the entire fused core) and executes a 7-stage, 1-result/clock streaming pipeline:
- **Stages 1–4:** Zero-multiplier radix-16 shift-add Q14 → Q16 rescaling (exact match to R2 `r2_scale`, using the 512-entry `exp.hex` mantissa ROM).
- **Stage 5 (pipelined):** Variable shift, ties-away-from-zero rounding, and signed Q16 saturation.
- **Stage 6 (pipelined):** Fused VLIW epilogue ALU (`0 = RESCALE_ADD` residual fuse, `1 = CENTER8` anchor subtraction, `2 = LOG8_ENCODE` pass-through, `3 = RELU_ADD`).
- **Stage 7 (pipelined):** Direct zero-multiplier Q16 → signed 8-bit Log8 re-encoder (`1/8`-octave resolution), ready to stream straight into the next layer's MXU.

## Measured Nangate45 Results (Yosys + ABC + OpenSTA, 10 ns clock)

| Design (Nangate45, Zero-Mul Asserted) | Mapped Area (`mm²`) | Critical Path (`ns`) | Max Freq (`MHz`) | Slack @ 10 ns (`ns`) | Vectorless Power (`mW`) | Leakage (`mW`) | Drain BW (`res/clk`) |
|---|---:|---:|---:|---:|---:|---:|---:|
| **`r3_vpu_lane` (1 lane, 7-stage)** | `0.011084` | `3.2657` | `306.21` | `+6.7006` | `1.26` | `0.24` | `1` |
| **Fused Core v1 (unpipelined Stg 5)** | `0.391314` | `5.3175` | `188.06` | `+4.6488` | `53.63` | `8.83` | `16` |
| **Fused Core v2 (pipelined Stg 5/6/7)** | **`0.402405`** | **`2.9538`** | **`338.55`** | **`+7.0055`** | **`50.46`** | **`9.06`** | **`16`** |
| *R2 v2 Log8 2-lane + scalar (ref)* | *`0.274924`* | *~`4.48`* | *~`223`* | *`+5.5178`* | *`39.19` (VCD)* | *`5.73`* | *`2`* |

### Key Takeaways & TPU $O(N)$ vs $O(N^2)$ Scaling Lesson
1. **Bit-exact zero-bubble verification:** All **512/512** back-to-back Tile 0 (`RESCALE_ADD`) → Tile 1 (`CENTER8`) Q16 outputs *and* all **512/512** directly re-encoded Log8 bytes match the Python oracle with **0 differing bits**.
2. **Pipelining Stage 5 → Stages 5/6/7 delivered `+80.0%` higher Fmax** (`188.06 → 338.55 MHz`) and **`-5.9%` lower power** (`53.63 → 50.46 mW`) for only `+2.8%` area.
3. **Why TPU builds `128×128` MXUs (not `16×16`):** On `16×16` (`256` PEs), 16 VPU lanes cost `0.178 mm²` (`44.3%` of the core). Scaling the measured Nangate45 PEs (`876.2 µm²` Log8 vs `1,038.5 µm²` real OCP FP8 E4M3) to a real TPU-sized **`128×128` MXU (`16,384` PEs + `128` VPU lanes)** shrinks VPU overhead to **`9.0%` of total core area** (`1.419 mm²` VPU + `14.356 mm²` Log8 MXU = **`15.77 mm²`**, vs **`18.43 mm²`** for an equivalent `128×128` **OCP FP8 E4M3** MXU + 128 lanes — a **`-14.4%` total core area win**, `-24.8%` MXU power, and `+21.4%` higher MXU Fmax with `128` fused results/clock!).
