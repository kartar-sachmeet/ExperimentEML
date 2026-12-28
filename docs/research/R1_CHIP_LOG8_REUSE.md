# Decision 1A · Log8 resident weights on a SKY130 1×1 tile

**Two lanes with four weights each.** The [wrapper](../../hardware/r1_chip/tt_um_r1_log8_reuse.sv) mapped to 7,981.4048 µm², or 52.17% of an assumed 15,300 µm² core. A 16-term dot requires four passes and host addition. The [original chip](R1_CHIP.md) and its archived layouts remain separate. The [physical archive](R1_CHIP_LOG8_REUSE.json) records a separate Docker build.

## Decision 1A physical results · 21 December 2026

**The 2 × 4 design fits the local 1×1 trial.** It saves clocks but costs 41.97% more energy per dot than the original Log8-only layout on identical bytes. Its average active power rose from 157.06 to 288.04 µW, more than offsetting the 22.59% shorter trace. Keep the original Log8-only control for low-energy comparisons.

The routed cells occupy 9,303 µm² (61% utilization) before 4,775 well/substrate ties. The DEF matches the 161 × 111.52 µm outline and all 43 met4 signal rectangles. VDD and VSS connectivity passed. Detailed routing and post-fill antenna checks found zero violations (0 nets, 0 pins). KLayout LVS matched the stream against concatenated SKY130HD library and top CDL. The default BEOL/grid deck reported zero violations. Expanded flat and hierarchical FEOL/BEOL DRC each reported zero violations. The hierarchical run took 6,506.4 seconds.

| Post-fill Liberty corner at 25 MHz | Setup slack (ns) | Hold slack (ns) |
|---|---:|---:|
| tt_025C_1v80 | +24.5670 | +0.4218 |
| ss_100C_1v60 | +12.5320 | +0.9283 |
| ff_n40C_1v95 | +29.2278 | +0.1551 |

All three 40 ns runs passed slew, capacitance and fanout reports. Extraction covered 1,050 nets with no partially annotated drivers. The 23 unannotated drivers are 16 unused tie-high pins and seven dummy clock-load outputs. The first route passed timing but exceeded slew and capacitance limits. The reported run uses 0.66 placement density, a 0.35 met1–met2 routing resource adjustment, 0.40 ns hold repair margin and 60% slew and capacitance repair margins before and after hold repair.

### Energy per 16-term dot

The post-fill gate replay matched `host_reuse.py` on all 1,933 cycles (77.32 µs). OpenROAD annotated all 3,689 activity pins at TT. Total power of 288.044423 µW gives **347.99367 pJ/dot** over 64 outputs.

| Serial control | Matched 64-dot pJ | Reuse change | [Archived 128-dot pJ](R1_CHIP.md) | Reuse change vs archive |
|---|---:|---:|---:|---:|
| Log8 only | 245.11549 | +41.97% | 279.14 | +24.67% |
| Paired Log8 | 376.05124 | −7.46% | 417.57 | −16.66% |
| Paired INT8 | 421.95216 | −17.53% | 408.67 | −14.85% |

The matched controls replay the archived post-fill routes for 2,497 cycles each (99.88 µs) including count reads. Their SPEF hashes match [R1_CHIP.json](R1_CHIP.json). The original 128-dot experiment used separately quantized uniform real inputs, no count reads and 4,865 cycles. Seed 417 alone does not make those traces equivalent.

## What fits the synthesis budget

Yosys 0.71+post (5628c13240f670b97aaaca3d47940c4afb8ff572) on mid-dev-singh, SKY130HD typical 1.8 V 25 °C, same flattened mapping script for all rows. The ceiling is 10,710 µm². Cells are final Liberty-mapped instances including ties. Flops include enabled storage.

| Top / lanes | Terms per lane | Cells | Flops | Area (µm²) |
|---|---:|---:|---:|---:|
| tt_um_r1_dot, WITH_INT8=0 | 16 | 525 | 48 | 4,053.8880 |
| **2** | **4** | **914** | **109** | **7,981.4048** |
| 2 | 8 | 1,056 | 177 | 10,691.5040 |
| 2 | 16 | 1,322 | 309 | 15,302.1760 |
| 3 | 4 | 1,394 | 160 | 11,831.3472 |
| 3 | 8 | 1,528 | 261 | 15,564.9280 |
| 3 | 16 | 1,936 | 458 | 22,642.9664 |
| 4 | 4 | 1,787 | 210 | 15,355.9776 |
| 4 | 8 | 1,974 | 344 | 20,377.0432 |
| 4 | 16 | 2,483 | 606 | 29,558.3488 |

At four terms, three lanes already exceed the ceiling. Two eight-term lanes leave only 18.496 µm² below it, less than one mapped dfxtp_1 flip-flop. Four terms leave 2,728.5952 µm² for physical overhead. Neither margin predicts routability. The chosen bank uses 64 edfxtp_1 bits. The approximate core denominator and mapping exclude placement, clock tree and timing repairs.

## Pin contract

Use the same 43 TT signals, with uio_out and uio_oe tied low. Drive ui_in with the payload, uio_in[3:0] with the opcode, [6:4] with the result lane and [7] with the simultaneous write flag. Sample combinational reads after the enabled rising edge with inputs stable. Synchronous active-low reset overrides ena and invalidates the bank. Disable holds state and forces output zero. Use direct [pe.sv](../../hardware/r1_local/pe.sv) without PE_PIPE. Supported N_LANES is 1 through 8 and TERMS is 2, 4, 8 or 16.

| Opcode | Action |
|---|---|
| 0 | Read 0xB0 plus active bit 3, fixed Log8 mode 0 in bit 2, full bank bit 1 and done bit 0. |
| 1 | Start only when inactive, full and ui_in[0] is zero. Clears done and activation count. This releases the previous results. |
| 2 | While active broadcast one encoded x to all lanes. The final term sets done and ends active. |
| 3 | While inactive append one weight, all terms of lane 0 first, then lane 1, etc. A write to a full bank starts replacement at byte zero. |
| 4–7 | Read signed Q14 bytes low to high for the selected lane. With bit 7 set, a valid done read also appends ui_in as a weight. Invalid or early reads return zero and cannot append. |
| 8 / 9 | Read accepted activation count / resident byte count. Full counts are TERMS / N_LANES × TERMS. |
| 10–15 | Reserved. Return zero. |

Every combined read/write advances the loader, including retries. Clear bit 7 on repeated reads. The first replacement byte blocks new starts until the bank fills. Done and the completed activation count survive replacement. Results can stall indefinitely, even during a complete reload. The host must finish reading before issuing another start. This follows the dependency in [early reload](R1_RELOAD.md) without a second matrix.

Only an accepted load enables the addressed byte. Bank contents need no reset because partial banks cannot execute. Both PE operands clamp to zero outside accepted activation cycles. The first accepted term asserts clear and becomes the new sum. Subsequent idle edges add zero. This isolates operands and holds state while clocks still run. No clock or energy savings were measured. Each product has magnitude at most 16,384, so 16 + log2(TERMS) signed bits cover both endpoints. Sign extension preserves 32-bit readback and lets synthesis trim redundant accumulator bits.

## Measured RTL clocks

[Tests](../../tests/test_r1_chip_reuse.py) generated pin traces with the [offline host](../../hardware/r1_chip/host_reuse.py) and the original independent mathematical Log8 oracle. [Icarus replay](../../hardware/r1_chip/smoke_reuse.sv) checked every output byte and both TT tie-offs. Each serial/early case includes one reset, two matrices, 32 vectors per matrix, one load-count check per matrix, and start, activations, status, count and four reads per lane per vector. Seed 713 includes directed extrema and signed zeros. Edge traces include refused starts, mid-vector loads, a disabled final activation, partial replacement, stalled reads, 31 idle status cycles, reset while disabled and random commands.

| Lanes × terms | Serial | Early | Edge trace |
|---|---:|---:|---:|
| 2 × 4 | 979 | 971 | 626 |
| 4 × 16 | 2,371 | 2,355 | 802 |
| 3 × 8 | 1,523 | 1,511 | 686 |
| 1 × 2 | 583 | 581 | 590 |

**Matched 16-term comparison.** Seed 417 supplies two encoded rows and 32 vectors of random bytes. The original Log8-only wrapper took 2,497 clocks for 64 dots (one reset plus 64 × 39 including count). The default took **1,933 clocks**, 564 fewer (22.59%). This includes one reset, eight cold writes, four load-count reads and 128 × 15 vector cycles. Three replacements overlap the preceding eight result reads each. Verilator independently passed all five default/control traces totaling 7,006 clocks.

| Payload bytes | Original | Reuse |
|---|---:|---:|
| Weights | 1,024 | 32 |
| Activations | 1,024 | 512 |
| Result bytes | 256 | 1,024 |

The weight traffic ratio is 32× and the combined operand ratio is 2,048/544 = 3.765×. The host replays the batch per four-term slice and adds four signed partials per output exactly in Q14. The extra output bytes explain why the clock reduction is smaller. These clocks exclude host computation and board delays. No energy ranking follows from the [array activity study](R1_ARRAY_ACTIVITY.md).

## Reproduce and qualify

Use Icarus 13.0, Verilator 5.054 with a C++ compiler and the [original ORFS platform revision](R1_CHIP.md#reproduce). Liberty SHA-256 was ec0e1067a35c8bf20b11e58d1e8ac53326067e4dac84a125cc1b917a3518d0d9.

```bash
python3 -m pytest -qs tests/test_r1_chip_reuse.py tests/test_r1_chip_host.py tests/test_r1_chip_replay.py
bash hardware/r1_chip/map_reuse.sh "$SKY/lib/sky130_fd_sc_hd__tt_025C_1v80.lib"
```

### Local physical run

Use the [same ORFS platform and TT template](R1_CHIP.md#reproduce) under `/tmp/r1-sky-proto` or set `SKY`. The runner uses the local `ghcr.io/librelane/librelane:3.0.17` image with networking disabled. Each run writes to a new directory under `/tmp/r1-reuse-pnr`. For a fully offline run, set `CORNERS` to a directory containing the two additional Liberty files. Otherwise the host fetches missing files from [Efabless SKY130HD timing](https://github.com/efabless/skywater-pdk-libs-sky130_fd_sc_hd/tree/master/timing) and verifies the pinned SHA-256 values. The local Ciel directory was empty. TT comes from ORFS.

```bash
# Omit CONTROLS if the two original r1-final-{0,1}-1x1/rc directories are unavailable.
CONTROLS=/tmp bash hardware/r1_chip/run_reuse_pnr.sh
```

The runner retains the generic ABC pass before Liberty mapping with Yosys 0.62. With this image, skipping it mapped to 10,356.1824 µm². The selected run used 957 cells, including 109 flops, and 8,254.1664 µm² before physical optimization. Keep the earlier Yosys sweep separate. OpenROAD uses the original experimental power mesh, met4 signal ceiling, propagated clocks, 0.25 ns uncertainty, 0.2/4 ns input delays, −0.2/4 ns output delays, 0.2 ns input transition and 0.02 pF loads. Each Liberty corner uses the same nominal RC model on the well-tied database.

The power window includes reset, bank loads, reads and reloads. The zero-delay Icarus test checks every output byte and both tied buses. Its expected bytes decode to four signed partials per dot whose host sum matches the independent Q14 oracle. Well taps have no logic ports. The simulation gives those instances empty models. Power excludes host additions, conversions, pads, board energy and delay-induced glitches. This test uses random encoded bytes. Interpreting them as INT8 changes their numerical values.

The local decks omit some foundry rules. OpenROAD skipped unsupported LEF58 enclosure entries. Before release, pin the shuttle harness and PDK, check power pins and mesh, tap spacing, density and metal fill, run required extraction corners and official precheck, then measure idle and active energy separately on hardware. No shuttle submission or silicon measurement.
