# R2 · 64 rows × four Log8 contexts

## V2 pipelined drain · 22 December 2026

**At B=4 with HBM2, both two-byte key modes save 45.46% versus BF16-input Q14. INT8 still leads them by about 0.15 mJ/token.** Only B=1 beats both controls at the 45 nm SRAM assumption. At B=4, k2 spends 0.481 mJ/token more on DRAM alone than INT8. Centering adds a 28,672-byte anchor and one subtraction per new key component. Keep the correction pass selectable.

[Results and hashes](R2_SILICON_ARCHITECTURE.json) retain v1 at the root and add `v2`. The v1 measurements and replay below remain the historical comparison.

### V2 system projection

Energy in mJ per decoded token at T=2,048 and 45 nm SRAM. The last four columns give percentage savings relative to each control. Negative values mean higher energy. The JSON includes all three SRAM assumptions.

| B | Memory | center8 | k2 | center8+k2 | INT8 | BF16 | k2 vs INT8 | k2 vs BF16 | combined vs INT8 | combined vs BF16 |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | HBM2 | 63.7138 | 64.4443 | 64.4459 | 65.6284 | 122.7610 | +1.80 | +47.50 | +1.80 | +47.50 |
| 1 | LPDDR5 | 96.9076 | 97.9560 | 97.9582 | 98.8216 | 189.0486 | +0.88 | +48.18 | +0.87 | +48.18 |
| 4 | HBM2 | 17.3382 | 18.0687 | 18.0703 | 17.9175 | 33.1306 | -0.84 | +45.46 | -0.85 | +45.46 |
| 4 | LPDDR5 | 26.1150 | 27.1634 | 27.1656 | 26.6937 | 50.6437 | -1.76 | +46.36 | -1.77 | +46.36 |
| 8 | HBM2 | 10.9490 | 11.6795 | 11.6810 | 11.5274 | 20.3703 | -1.32 | +42.66 | -1.33 | +42.66 |
| 8 | LPDDR5 | 15.6562 | 16.7047 | 16.7068 | 16.2341 | 29.7543 | -2.90 | +43.86 | -2.91 | +43.85 |
| 16 | HBM2 | 7.7543 | 8.4848 | 8.4864 | 8.3323 | 13.9901 | -1.83 | +39.35 | -1.85 | +39.34 |
| 16 | LPDDR5 | 10.4268 | 11.4753 | 11.4774 | 11.0042 | 19.3096 | -4.28 | +40.57 | -4.30 | +40.56 |
| 32 | HBM2 | 6.1570 | 6.8875 | 6.8891 | 6.7348 | 10.8000 | -2.27 | +36.23 | -2.29 | +36.21 |
| 32 | LPDDR5 | 7.8122 | 8.8606 | 8.8627 | 8.3893 | 14.0872 | -5.62 | +37.10 | -5.64 | +37.09 |

**B=4 k2 idle logic falls from 2.411222 to 0.325366 mJ/token**, a modeled reduction of 2.085856 mJ/token (86.51%). V1 includes both tile and vector idle leakage. This change combines faster scaling, overlap, new mapped cells and a different issue schedule. Holding the v2 hardware and dynamic work fixed, waiting for all 133 capture, drain and flush clocks after every burst would cost another 0.081015 mJ/token in leakage. This isolates the effect of overlap alone. Modeled throughput rises from 1.763 to 7.794 tokens/s for k2.

The [schedule](../../hardware/r2_tile/system_energy.py) charges a cold bank per projection, QK pass and PV matrix. It counts one issue per clock, 128 pair accepts per quartet including padding, one capture and four flush clocks. Within a matrix, consecutive bursts are separated by max(depth, 128) clocks. Short PV bursts can stall. Only the last burst pays the full tail. B=4 k2 has 7,405,824 issue clocks, 1,344,704 pair accepts, zero additional stalls, 256,640 cold clocks and 28,894.25 tail clocks per token. Scalar work remains serialized. Bulk transfers overlap as in v1. The scratch budget retains 32-bit slots and v1's sum traffic allowance even with direct drain. The model assumes adequate scale, scratch and bank bandwidth.

### V2 matched activity

| Integrated tile and two lanes | Area mm² | Issue mW | Overlap mW | Issue leakage mW | Annotated pins | Max slack ns |
|---|---:|---:|---:|---:|---:|---:|
| Log8 v1 PE | 0.267190 | 35.5850 | 38.2605 | 5.7347 | 579307 | 5.5178 |
| INT8 | 0.320741 | 42.9437 | 45.5308 | 7.0415 | 748041 | 5.0317 |
| BF16-input Q14 | 0.369537 | 54.8783 | 57.6389 | 8.5740 | 843231 | 5.4526 |

All three clusters use 138 ICGs, the same pinned Nangate45 flow and ideal 10 ns clock as v1. Zero pins were unannotated. The separately mapped common scalar unit adds 0.007734 mm² and consumes 0.925740 mW over 6,734 clocks with 23,827 annotated pins. Yosys ran `check -assert` and rejected inferred multiplier and MACC cells in the Log8 cluster and scalar unit. Both controls keep their PE multipliers. These are pre-layout, zero-delay estimates. The small gap to INT8 may change with routed clocks, glitches, actual memory or different activity.

[Replay inputs](../../hardware/r2_tile/pipeline.py) repeat each real block-14 length-16 slice eight times to exercise depth 128. They use two identical banks per group, independent synthetic Q9 scales and a scratch add on the second result. These are proxy bursts. Each phase concatenates four 128-clock windows from groups 4–7, following four warmup groups. The first bank issues while loading the second. The second issues while draining the first, with one capture clock and 127 pair accepts. Mapped replay checks all outputs including tails outside the windows. Each overlap window contains 122 valid output pairs. The measured difference also includes loader and control changes. Use issue power per issue clock and the overlap-minus-issue difference per pair as an approximation. Charge issue-phase leakage outside issue, scalar leakage outside scalar execution and no extra dynamic power during cold fill or flush. Compare across formats within this replay. V1's 101/64 activity factor came from a different, bubbled schedule.

### Arithmetic and quality

[Cluster v2](../../hardware/r2_tile/cluster.sv) reads two adjacent rows from the tile's saved quartet each clock while the next quartet accumulates. Hold scale_valid low to pause intake. Each [scaler](../../hardware/r2_tile/vector.sv) maps a signed Q9 scale through the 512-entry exp2 ROM, processes four coefficient bits per shift-add stage and rounds the signed Q14 dot to Q16 with ties away from zero. Supply the Q16 base four clocks after acceptance. The registered result is valid on the fifth edge including acceptance. Scratch must accept every valid pair. Per-lane overflow signals saturation of either the term or the sum.

The [Python mirror](../../hardware/r2_tile/quality.py) subtracts the first post-RoPE key, encodes the primary byte, reconstructs it through the ROM and encodes the error with its own peak. Two QK passes use separate scales including the 3.5-octave divisor. The correction adds to the first rounded result. A zero key can drive the combined scale below −64 octaves. Clamp there since every int32 dot then rounds to zero. As in v1, the caller handles byte encoding, maxima, masks, signs, scale preparation and scratch scheduling.

Scalar op 6 adds two Q16 operands wide and returns the sign-extended signed 25-bit code clamp((a+b+32) >> 6). Shift left six on read. Apply to embeddings and every residual write. Op 7 adds Q16 values. The scalar clip flag marks residual saturation and overflow marks linear or 48-bit reduction saturation. RMSNorm uses reconstructed squares, Q9 gamma logs and a log ratio. RoPE adds two reconstructed signed terms. Natural-unit conversion uses 739/512 and log2 and exp2 both use nine address bits. The [64-document study](R1_FULL_BLOCK_LOG8_64DOC.md) used wider Q20 and Q18 intermediates, so its losses do not establish this datapath's quality.

**Four DeepSeek openings, 512 next tokens, all 197 projections.** The paired BF16-parameter FP32 reference scored 4.891385 nats/token. The center8+k2 mirror scored 4.896742, a **+0.005357** difference. Correct predictions were 144 versus 143, with 456 matching predictions. The two WikiText deltas were −0.004405 and +0.025493. The two Python deltas were −0.070422 and +0.070763. Residual codes ranged from −3,862,326 to 3,749,835. No linear or residual clipping occurred. The point estimate is below +0.02, but two openings exceeded it. Equal quality remains unresolved. No v2 NLL was run for standalone k2, INT8 or the BF16-input Q14 energy control.

Icarus matched 4,096 expanded fixture dots per format, a blocked depth-one drain, 6,734 scalar cycles including directed saturation, and 1,056 synthetic centered QK passes. A second pilot reproduced the same scores and captured 28,672 real QK passes across all 28 layers, four openings, head zero, final query, all 128 keys and both passes. Icarus matched every sampled scale, base and result transaction with zero overflow. The decoder ran in software using the R1 Q14 CPU kernel. This tests arithmetic samples, without simulating an entire decoder in RTL.

### Reproduce v2 offline

Use the same platform and fixtures as v1, the [pinned corpus](R1_Q14_MULTI_MODEL.md#reproduce-locally), PyTorch 2.15.0+cpu and Transformers 4.57.3. Run from the repository root with the project Python environment active.

```bash
set -euo pipefail
export R2_FIXTURES=/tmp/s2v2 PYTHONPATH=/tmp/r1-timing.DRR1XM/lib
export HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES="" TOKENIZERS_PARALLELISM=false
export OMP_WAIT_POLICY=PASSIVE OMP_NUM_THREADS=6 MKL_NUM_THREADS=6 OPENBLAS_NUM_THREADS=1 MALLOC_ARENA_MAX=2
src=hardware/r2_tile
work=$(mktemp -d)
python -m hardware.r2_tile.fixture "$R2_FIXTURES" "$work"
python -m hardware.r2_tile.pipeline "$work"
python -m hardware.r2_tile.vector_trace "$R2_FIXTURES" "$work"
bash "$src/flow.sh" "$work" verify_v2 | tee "$work/v2.log"
g++ -std=c++17 -static -O3 "$src/replay.cpp" -o "$work/replay"
bash "$src/flow.sh" "$work" c0 c1 c2 scalar
bash "$src/flow.sh" "$work" measure_v2 c0 c1 c2 scalar
python -m hardware.r2_tile.quality /tmp/r1-timing.DRR1XM/model "$work"
bash "$src/flow.sh" "$work" verify_nll | tee "$work/verify_nll.log"
python -m hardware.r2_tile.report_v2 "$work" > "$work/report.json"
python -m hardware.r2_tile.system_energy --v2
python -m pytest -q tests/test_r2_tile.py
```

## V1 serial baseline

**21 December 2026** · [Results, hashes and sweeps](R2_SILICON_ARCHITECTURE.json) · [RTL](../../hardware/r2_tile/cluster.sv) · [Energy model](../../hardware/r2_tile/system_energy.py)

**Keep k2 selectable.** In the B=4, 2,048-token HBM2 scenario, k2 uses 41.75% less modeled energy than BF16-input Q14, but 3.26% more than INT8. At equal byte width, center8 saves 4.24% versus INT8. The serial vector drain and idle leakage are consequential. For k2, the model assigns 2.41 mJ/token to idle logic alone. Prioritize measuring idle power and pipelining that drain before replicating the tile.

**Equal quality remains unverified.** The [four-opening CPU pilot](R1_FULL_BLOCK_LOG8.md) gave k2 −0.00728 nats/token versus its BF16 reference, with a 95% interval of [−0.02171, +0.00716]. Center8 reached +0.02135, outside the 0.02 point target. Use k2 versus BF16 as a conditional equal-quality comparison only. The CPU used Q20/Q18 intermediates and a BF16-source floating reference. This experiment uses a narrower vector unit and a fixed-point BF16-input control. It cannot transfer those NLLs to RTL. A matched end-to-end loss run is still needed.

### Matched mapped activity

All rows use the same 10 ns ideal clock, Nangate45 typical library, hierarchical Yosys 0.62 synthesis and ABC load constraints, OpenROAD dcf36133 and 5 fF outputs. Power is a zero-delay gate VCD estimate before layout. Area is mapped cell area. No CTS, placement, SPEF, SRAM macros, delay glitches, clock-gate electrical signoff or silicon measurement.

| Format | Area off / on mm² | mW off / on | pJ per length-16 dot off / on | ICG saving | Pins off / on |
|---|---:|---:|---:|---:|---:|
| Log8 v1 | 0.245471 / 0.245921 | 34.1827 / 30.3279 | 33.7154 / 29.9133 | 11.2771% | 521489 / 521879 |
| INT8 | 0.299471 / 0.299921 | 38.6526 / 34.7868 | 38.1241 / 34.3112 | 10.0013% | 690961 / 691351 |
| BF16-input Q14 | 0.348092 / 0.348541 | 50.0853 / 46.2291 | 49.4005 / 45.5971 | 7.6991% | 785713 / 786103 |

[Replay](../../hardware/r2_tile/replay.cpp) adapts the [R1 v2 flow](R1_ARRAY_V2_LOG_NATIVE.md). It exhausts mapped combinational truth tables in Icarus, samples CLKGATE_X1 enables after settling during clock low, then updates enabled DFFs together. Two-state initialization, reset and warmup precede measurement. All seven designs have zero unannotated pins. The worst max/min slacks across synthesized designs are +5.0554/+0.0894 ns. High fanout on clocks and broadcasts makes these poor predictors of routed timing.

The [fixture](../../hardware/r2_tile/fixture.py) checks R1 hashes before repacking. Each of eight consecutive 64-row blocks pairs with four consecutive activations from the same ordinal quartet. DeepSeek block 14 MLP down columns 0–15 retain their original 8,960-column normalization. Warmup uses positions 0–15 and rows 0–255. Measurement uses positions 16–31 and rows 256–511. Each epoch takes 16 cold load clocks, four 20-cycle windows of 16 issues and four bubbles, then five tail clocks including one idle. Writes of the next bank overlap issue. Read data is zero on bubbles. Multiply total mW by 1,010 ns and divide by 1,024 dots. The percentages compare these exact schedules. No extrapolation to a stall-free ICG saving is justified.

### Datapath and verification

- [Tile](../../hardware/r2_tile/tile.sv) instantiates 256 direct [v1 PEs](../../hardware/r1_local/pe.sv). Log8 keeps every Q14 term without the v2 cutoff. INT8 and BF16 retain their original multipliers. Yosys rejects inferred multiplier/MACC cells in Log8 and vector logic. Each accepted x presents four contexts. One selected bank supplies 64 weights shared across those contexts. The two external banks use combinational read data and edge writes. The loader routes the payload directly to the SRAM addressed by we and wa. Set depth_minus_one before filling and hold it through both banks. Set reuse on the last issue to run another quartet. EARLY_RELOAD defaults on. No partially filled bank can issue.
- Each row gates its accumulator and capture clocks independently of the other clock domain. Another two gates qualify read/write counters. The ungated control uses identical enables and neutral operands. The 130 latch-based gates add 449.54 µm². Inactive external memories receive no enable. Four 2,048-bit beats retire one quartet. Backpressure holds data and permits one pending result. At depth 8,960 the maximum absolute sum is 146,800,640. Only final sums leave the tile.
- [Vector micro-ops](../../hardware/r2_tile/vector.sv) use signed Q16 linear and Q9 log2 values, a 48-bit reduction, one 512-entry log table and **one** 9-bit-address exp2 table derived from [exp36](../../hardware/qwen_hbm/exp36.hex). INIT seeds Nε, SQUARE adds reconstructed squares, NORM adds half the log ratio to log magnitude plus gamma. ROT0/ROT1 sum two signed products, CENTER subtracts the first rotated key. DOT, 16 STEP cycles and BASE or CORRECT scale each Q14 sum with serial shift-add and combine k2 passes. NAT approximates log₂e by 739/512. SOFTSUM accumulates exp2 of max-subtracted legal scores after zero INIT. PROB subtracts the denominator log. SWIGLU takes the converted gate and combined gate/up magnitude log. LOG and EXP convert representations. The caller handles signs, zero masks, peaks, causal selection, scratch replay, key residual encoding and scheduling. Inputs and results must fit the fixed widths. The prototype lacks overflow detection.
- [Cluster](../../hardware/r2_tile/cluster.sv) selects an output row for direct drain or accepts scratch operands. Tile and vector are measured separately. Their sum excludes the optional bypass mux. Vector-only replay used **1.02652 mW, 10.2652 pJ/clock, 0.011180 mm², 32,905 pins**. The [oracle](../../hardware/r2_tile/reference.py) uses the 32 MLP slices as arithmetic stimuli with generated rotations, unit gamma, first-row centering and two independently encoded QK terms. These are proxy inputs for attention, not captured attention states.
- Icarus checked 2,048 dots per format, gating setting and fixture (real and seed-713 uniform), plus 6,849 vector cycles per fixture. The [depth bench](../../hardware/r2_tile/depth_tb.sv) checked 768 positive and negative extrema with reuse, overlap and a blocked drain. The [cluster bench](../../hardware/r2_tile/cluster_tb.sv) checked direct two-scale combination. Mapped replay independently checked both real epochs and the vector sequence. See [tests](../../tests/test_r2_tile.py).

### System projection

One decode token per context, 28 layers, hidden 1,536, FFN 8,960, vocabulary 151,936, 12 query and two KV heads of width 128. Default B=4, T=2,048 including the current key/value, 45 nm SRAM proxy and HBM2. Each billion pJ equals one mJ.

| Mode | Off-chip bytes/token | pJ/token | Logic mm² | Logic + SRAM mm² | tokens/s | tokens/s/mm² |
|---|---:|---:|---:|---:|---:|---:|
| Log8 center8 | 417,146,880 | 19,885,756,386 | 0.2571 | 6.4443 | 2.294 | 0.3560 |
| Log8 k2 | 432,257,024 | 21,442,466,942 | 0.2571 | 6.4443 | 1.763 | 0.2736 |
| INT8 | 417,118,208 | 20,765,766,574 | 0.3111 | 6.4983 | 2.294 | 0.3530 |
| BF16-input Q14 | 832,370,688 | 36,812,574,337 | 0.3597 | 11.0820 | 2.294 | 0.2070 |

Projection weights including the vocabulary head total 1,543,569,408 elements. Multiply by bytes/element and divide by B for off-chip reads and SRAM writes. SRAM reads multiply that amount by ceil(B/4). B=4 saves exactly 4× weight read bits per token versus B=1 at fixed width. Larger batches save off-chip reads while time-sharing the four contexts. The model charges full activity for incompletely filled quartets. Row scales, gamma, QKV bias and a common RoPE row add 3,768,320/B bytes and an embedding adds 6,144 bytes.

KV payload is 14,336 bytes per position for INT8 and center8, 21,504 for k2 and 28,672 for BF16. Read T−1 and write one. Charge 448 scale bytes per position, or 672 for k2. Center8 writes a 28,672-byte Q16 anchor at T=1 and reads it thereafter. GQA uses groups of four and two queries per KV head, pads QK rows to 64 and streams V transposed. KV traffic assumes perfect staging and reuse. No off-chip partial sums, line padding or protocol overhead.

Tile cycles scale issued 64-weight beats by 101/64. The model serializes tile and scalar vector work and overlaps bulk transfer at a configurable 256 GB/s. Each drain takes 18 clocks. Other counts are explicit in the JSON, including proxy cycles for packing, residuals and bias. Vector energy uses the measured mixed-op average. Scratch charges two 32-bit reads and one write per non-drain operation and per drained dot, plus a sum write. The model adds packed activation, KV and metadata traffic separately. Inactive logic incurs leakage only, assuming system clock isolation. The model omits uncharacterized SRAM standby, DMA, NoC, PHY overhead beyond the pJ/bit assumptions, host, cooling and regulator losses. Config.idle_mw and extra_pj allow additional costs. These are scenario estimates, with no full decoder controller or measured token rate.

Area assumes two 64 × 8,960 weight banks and per-context Q16 space for two FFN vectors, four hidden vectors and one score head. Stream logits. Use [Intel's 45 nm 0.346 µm² bitcell](https://www.intel.com/content/dam/www/public/us/en/documents/research/2008-vol12-iss-2-intel-technology-journal.pdf#page=47) at assumed 70% array efficiency. Exclude routing, external memory and control. This estimate dominates area and requires macro validation.

#### Energy sensitivity

The [30 cases](R2_SILICON_ARCHITECTURE.json) cross five batches, three SRAM assumptions and two DRAM costs. These span different capacities, voltages and access organizations. They are sensitivity anchors, not process scaling laws. Logic, period and area stay fixed.

- 45 nm uses [Horowitz's 8 KB example as tabulated by NYCU](https://twins.ee.nctu.edu.tw/courses/ca_23/class%20note/CA_lec01-chapter%201-Fundamentals.pdf#page=42), 5 pJ/32 bits or 0.15625 pJ/bit. Assume write parity.
- 28 nm uses the optimistic [128 kb FD-SOI read minimum](https://portal.research.lu.se/en/publications/a-128-kb-7t-sram-using-a-single-cycle-boosting-mechanism-in-28-nm/) of 0.0084 pJ/bit. Estimate writes with the 484/650 ratio from [Mori et al.](https://www28.cs.kobe-u.ac.jp/~shin/pdf/a23.pdf). Those are different low-voltage macros. Neither establishes 100 MHz operation at this energy.
- 7 nm uses [Azul's scaled CACTI 36 KB estimate](https://people.csail.mit.edu/emer/media/papers/2020s/2024/2024.10.micro.azul.pdf#page=12), 10.9 pJ/96 bits, with write parity. At B=4 HBM2, k2 ranges from 20.208 to 21.442 mJ/token across these three assumptions.
- [Fine-Grained DRAM](https://www.cs.utexas.edu/~skeckler/pubs/MICRO_2017_Fine_Grained_DRAM.pdf#page=2) estimates HBM2 at 3.97 pJ/bit. Use [LLMET Table 2](https://arxiv.org/pdf/2607.26491#page=4)'s LPDDR5 proxy of 6.6 pJ/bit, explicitly borrowed from HBM2E. Assume symmetric reads and writes. Neither figure is a board measurement here.

| B | HBM2 center8 | HBM2 k2 | HBM2 INT8 | HBM2 BF16 | LPDDR5 k2 | LPDDR5 BF16 |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 68.466 | 70.023 | 70.619 | 129.685 | 103.535 | 195.973 |
| 4 | 19.886 | 21.442 | 20.766 | 36.813 | 30.537 | 54.326 |
| 8 | 13.500 | 15.057 | 14.380 | 24.058 | 20.082 | 33.442 |
| 16 | 10.308 | 11.865 | 11.188 | 17.681 | 14.855 | 23.000 |
| 32 | 8.712 | 10.268 | 9.592 | 14.492 | 12.241 | 17.779 |

All entries above are mJ/token at the 45 nm SRAM assumption.

### Offline reproduction

Use the repo Python environment, static G++, the local LibreLane 3.0.17 image and the pinned R1 Nangate platform (override PLATFORM if needed). Supply the [R1 v2 fixture directory](R1_ARRAY_V2_LOG_NATIVE.md#reproduce-offline) containing 197.npy and the three original format folders. The run used /tmp/s2v2. Raw traces remain local.

```bash
set -euo pipefail
src=hardware/r2_tile
export R2_FIXTURES=/tmp/s2v2
work=$(mktemp -d)
python -m hardware.r2_tile.fixture "$R2_FIXTURES" "$work"
python -m hardware.r2_tile.reference "$R2_FIXTURES" "$work"
bash "$src/flow.sh" "$work" verify | tee "$work/rtl.log"
g++ -std=c++17 -static -O3 "$src/replay.cpp" -o "$work/replay"
bash "$src/flow.sh" "$work" 01 00 11 10 21 20 vector
bash "$src/flow.sh" "$work" measure 01 00 11 10 21 20 vector
python -m hardware.r2_tile.report "$work" > "$work/report.json"
python -m hardware.r2_tile.system_energy
python -m pytest -q tests/test_r2_tile.py tests/test_r1_array_activity.py
```
