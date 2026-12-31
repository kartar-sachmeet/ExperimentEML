# R3 Pillar 4: TPU-Style Direct-Connect 2D/3D Torus ICI with Hardware In-Link Bit-Exact Q10/Q14 AllReduce Router

- **RTL:** [`hardware/r3_tpu_ici/ici_router.sv`](../../hardware/r3_tpu_ici/ici_router.sv) (`r3_ici_router` + `r3_ici_ring8`)
- **Self-checking 8-chip torus testbench:** [`hardware/r3_tpu_ici/tb_ici_8chip.sv`](../../hardware/r3_tpu_ici/tb_ici_8chip.sv)
- **Reproducible Nangate45 Docker flow:** [`hardware/r3_tpu_ici/run_pillar4.sh`](../../hardware/r3_tpu_ici/run_pillar4.sh)
- **Machine-readable results:** [`R3_PILLAR4_TORUS_ICI.json`](R3_PILLAR4_TORUS_ICI.json)
- **Tests:** [`tests/test_r3_pillar4_ici.py`](../../tests/test_r3_pillar4_ici.py)

## Architecture: Switchless Torus + In-Link Bit-Exact Collectives

In R2 (`R2_MULTI_CHIP_FABRIC.md`), doubling NVLink4 bandwidth at `1,500 ns` startup barely moved Llama-3 70B TP8 throughput (`27.45 → 27.46 tok/s`) because switched collectives were **startup-latency bound**. `r3_ici_router` adopts Google TPU's direct-connect 2D/3D torus ICI model while adding our unique **bit-exact associative 32-bit fixed-point in-link reduction**:

- **512-bit/cycle datapath (`16 × 32-bit` lanes)** matching Pillar 1/2's 16 MXU columns, with **zero multipliers** (strictly asserted by Yosys `select -assert-none t:$mul t:$macc`).
- **4 hardware collective opcodes (1-cycle hop latency):**
  - `0 = ICI_BYPASS`: 1-cycle wormhole pass-through (OCS-style faulty-rank bypass / P2P).
  - `1 = ICI_REDUCE_ADD`: In-link exact signed 32-bit associative Q10/Q14 addition + overflow detection (`0` differing bits across TP = 1/2/4/8/16!).
  - `2 = ICI_PEAK_MAX`: In-link 32-bit peak maximum reduction so Log8 shards agree on a shared exponent scale in a single hardware pass.
  - `3 = ICI_GATHER_FWD`: Simultaneously captures the completed reduced beat into local VMEM/VPU and forwards it to the next torus neighbor.

## Measured Nangate45 Hardware Results & 8-Chip Verification

| Metric (`r3_ici_router`, 512-bit/cycle, Nangate45) | Measured Value |
|---|---:|
| **Mapped Area** | **`0.013357 mm²` (`13,356.9 µm²`)** (`5.95%` of `16×16` MXU; `0.09%` of `128×128` MXU) |
| **Critical Path / Max Freq** | **`1.3351 ns` / `749.01 MHz`** (`+8.6235 ns` slack @ 10 ns) |
| **Peak Port Bandwidth (1 slice)** | **`47.94 GB/s`** (`10` slices = `479 GB/s` in `0.134 mm²`) |
| **Vectorless Power / Leakage** | **`1.5286 mW` / `0.2886 mW`** |
| **8-Chip Torus Ring Verification (`tb_ici_8chip`)** | **AllReduce (8/8) + PeakMax (8/8) + FaultBypass Chip 3 (7/8): `0` differing bits** |

## Multi-Chip Collective Latency & Llama-3 70B TP8 (`B = 4, T = 2048`) Projection

| Fabric Scenario (`P = 8` chips) | Rounds | `α` (`ns`) | Collective (`ms/step`) | Speedup vs R2 Coll | Total Step (`ms`) | Aggregate `tok/s` (`B=4`) |
|---|---:|---:|---:|---:|---:|---:|
| R2 NVLink4 1D Ring (baseline) | `14` | `1,500` | `6.808` | `1.00×` | `145.73` | `27.45` |
| R2 NVLink5 1D Ring (2× BW, same `α`) | `14` | `1,500` | `6.767` | `1.01×` | `145.69` | `27.46` |
| **R3 2D Torus ICI (Board, `100 ns`, R2 compute)** | **`8`** | **`100`** | **`0.341`** | **`19.96×`** | `139.26` | `28.72` |
| **R3 2D Torus UCIe (`15 ns`, R2 compute)** | **`8`** | **`15`** | **`0.115`** | **`59.20×`** | `139.03` | `28.77` |
| **R3 Full: Pillar 3 `MX-Log4` + 2D Torus ICI (`100 ns`)** | **`8`** | **`100`** | **`0.341`** | **`19.96×`** | **`92.37`** | **`43.30` (`+57.7%`)** |
| **R3 Full: Pillar 3 `MX-Log4` + 2D Torus UCIe (`15 ns`)** | **`8`** | **`15`** | **`0.115`** | **`59.20×`** | **`92.15`** | **`43.41` (`+58.1%`)** |
