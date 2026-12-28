# R1 with 32 independent weight readers

The December 18 [HBM32](R1_HBM32.md) checkpoint uses four logical readers and remains on hold. **Direct32 vector board verdict — HOLD.** The local replay passed. The first Direct32 run stopped during physical optimization. The subsequent drain revision routed and failed setup. Its board signature at 0x520 is 0x44333231. A striped HBM32 host or image will reject this layout.

## Local signoff preparation · 21 December 2026

**HOLD.** The archived route still fails the gate. No new Vivado result, integrated two-token replay, packaging or board run is claimed. The scripts add no waivers. Pre-existing vendor exceptions, including XPM pointer waivers, still need review.

### Build and audit

For offline staging in a fresh copy of HDK revision `c0671419010779e0ebcc136987ba2c8fd167b063`, use

```bash
R1_VECTOR=1 python3 -m hardware.r1_cloud.prepare "$hdk" direct32 --guarded --wide-scratch
```

The [build driver](../../hardware/r1_cloud/build_hbm32.sh) takes a **separate fresh checkout** and selects both options for `direct32`. Set `R1_WIDE_SCRATCH=0` to inspect the original inference. The driver runs native XSim, split resets and control simulation before implementation. It then calls the [audit](../../hardware/r1_cloud/direct32_signoff.py). To audit an existing candidate checkpoint on a licensed Vivado 2025.2 workstation, use a new output directory.

```bash
python3 -m hardware.r1_cloud.direct32_signoff "$routed_dcp" "$new_directory"
```

Archive the directory with the build inputs. Require exit 0 and `verdict.json` with `"verdict": "PASS"` and the expected checkpoint SHA-256. The [Tcl collector](../../hardware/r1_cloud/signoff.tcl) reopens the design read-only and reuses the existing global timing, clock and DSP checks. Missing measurements, unexpected geometry, unrecognized report formats and incomplete runs fail closed. A passing audit covers these routed checks only. Review physical placement, exceptions outside R1, reset reachability, clock modes and workload evidence independently.

| Area | Local evidence | Required from Vivado and integration |
|---|---|---|
| FIFO timing | The [stager](../../hardware/r1_f2/direct_signoff.py) verifies the pinned XDC digest and excludes R1 master and native FIFO launches from the broad false path. Four soft child Pblocks under `pblock_CL_SLR0` target native R FIFOs 28–31 in X4Y0 through X7Y0. The archived reports reproduce 71 overrides. | Confirm placement and unaffected shell exceptions. Require all 71 original DPOs, zero ignored positions and 10,785 distinct in-scope paths with matching CDC-15 DPO pairs, 4, 10 or 2.222 ns as applicable, finite nonnegative slack and passing bus skew. The [uniform stress experiment](r1_direct32/routed_fifo.md) had 306 of 340 misses on these four ports. No stress constraints are installed. |
| Reset and CDC | The guarded mux model passed 256 bursts and 4,096 beats on 32 ports. Icarus checked FWFT parameters, busy gating, stalled AR, partial R, split resets, fresh cold restart and replacement of a queued PASS by fault 0x40. | Require zero critical CDCs across the design, including the shell. The archive has 26. Run with vendor XPM, check reset pulse widths and recovery/removal, stopped clocks, DMA isolation, outstanding AW/W/B and OCL traffic. |
| Scratch | The local model compared 316,288 addresses and detected a corrupted write. The [RAM probe](../../hardware/r1_cloud/ram_probe.tcl) reads INIT and falls back to an engine functional netlist. Its parser extracted all 130 LUT5 masks in the archived **isolated candidate** netlist. These are separate from the 270 missing masks in the integrated narrow design. | Require zero REQP-1773 in the enabled rule and full DRC. The narrow probe compares ordered inputs and every truth-table bit on each WEA driver. Empty, ambiguous or unequal functions and remaining splits fail. For wide scratch verify the expected 618 width-36 blocks, timing of the 309-bank mux and full bit-exact system and ATG replay. |
| Clock coverage | The parser reproduces 35 unclocked pins, zero ordinary constant clocks and 883 constant-clock exclusions from the archived check. | Require zero no-clock pins, constant clocks and unconstrained internal endpoints including exclusions. Resolve protected PCIe and debug paths with full-shell evidence. Never add an invented clock to silence the report. |

### Cold restart contract

The [guard](../../hardware/r1_f2/reset_candidate/guard.sv) uses a configuration-initialized, one-shot cold interval. It waits for synchronized converter readiness before release. A trip freezes native handshakes except an already offered physical AR, retains ownership, resets the reader and client, and masks replies. The host rechecks status after result reads. Local resets cannot re-arm the supervisor. The [fixture](r1_direct32/reset_candidate.md) can exercise multiple explicit cold pulses. The staged design requires external supervision to discard the run, stop DMA, reset or isolate peers and all outstanding traffic, reload the configuration, then reload and verify memory. The shell has no demonstrated independent warm-restart guarantee. A lost reply invalidates the run.

### Repeat the local checks

Use Icarus and Verilator on PATH. Set `R1_TEST_HDK` to the pinned source tree for overlay tests and `R1_RAM_BUILD` to the archived 20261219-timing directory for the original inventory.

```bash
R1_VECTOR=1 .venv/bin/python -m pytest -q tests/test_r1_{direct32,direct32_signoff,hbm32,reset_candidate,ram_mapping,scratch_candidate,coverage}.py
```

## Routed timing met · 19 December 2026

Vivado 2025.2 build `2026_12_19-101811` routed all 1,054,921 routable nets with no routing errors. The archived post-route checkpoint SHA-256 matched `e223fcd6600f6588f4c8cd8dd20c147fe5bd1fba5721d7d37c7de95ef42b1fe9`. Control simulation passed. The core used zero DSPs.

| Clock | MHz | Setup ns | Hold ns |
|---|---:|---:|---:|
| Core clk_hbm_ref | 100 | +0.048 | +0.001 |
| Main clk_main_a0 | 250 | +0.074 | +0.010 |
| HBM clk_out1_clk_mmcm_hbm | 250 | +0.063 | +0.011 |

The routed timing summary reports zero failing setup, hold and pulse-width endpoints on constrained paths. Worst pulse-width slack was 0.000 ns. The 1 ps minimum hold margin warrants rechecking after any change.

**Board release remains on hold.** Review 26 critical CDC findings and 12,020 warnings. The timing coverage report identifies 35 unclocked PCIe pins, 883 constant-clock endpoints and one pulse-width-only pin. [AMD UG906](https://docs.amd.com/r/2025.2-English/ug906-vivado-design-analysis/Check-Timing-Section) defines this category by the checks applicable to the pin. It is not a pulse-width failure. DRC reported 132 warnings (130 REQP-1773, one PDCN-1569 and one RTSTAT-10) and one HDPRA-57 advisory. Verify endpoints and exceptions individually before release. No board throughput follows from this build.

### Bus skew on the reopened checkpoint

The December 19 read-only Vivado run verified the routed SHA-256 above before opening the design. All 175 reported bus-skew constraints passed. The summary covered each native HBM port 0 through 31 once per pointer group. Each group had a 2.222 ns limit.

| FIFO | Pointer | Checks | Minimum slack (ns) | Port | Report ID |
|---|---|---:|---:|---:|---:|
| Read data | Read | 32 | +1.896 | 14 | 25 |
| Read data | Write | 32 | +1.929 | 31 | 52 |
| Read address | Read | 32 | +1.853 | 21 | 93 |
| Read address | Write | 32 | +1.915 | 28 | 44 |

The other 47 constraints had minimum slack +2.480 ns. The worst native constraint reported 0.369 ns actual skew. These checks address FIFO pointers only within the native interfaces. Verify payload transfer, reset release, clock coverage and RAM write enables separately. The reopened reports retain 26 critical CDC findings, 12,020 warnings and the same DRC counts. No waivers were applied.

The preserved diagnostic archive contains `reports/bus_skew.rpt` (SHA-256 `198f47ed6104999cb1c09c9ff6b269251b01667a71ba8d5cb1520b4b42133082`), effective constraints, ignored exceptions and coverage reports.

### Remaining signoff work · 20 December 2026

The [FIFO review](r1_direct32/cdc_review.md) accounts for 142 R1 pointer checks including the seven master channels. False path 283 superseded all 71 R1 FIFO data delay constraints (10,785 endpoints). A [read-only inventory](../../hardware/r1_cloud/payload.tcl) requests raw delays, which require separate interpretation against the read and overwrite windows. Test reset recovery with requests and responses already stalled. The local model stranded a descriptor and exposed a stale response on separate reset sequences. Determine whether the vendor integration permits those sequences. The separate [reset candidate](r1_direct32/reset_candidate.md) passed 512 ordinary beats across all 32 ports and the adverse local tests. It depends on a new supervised restart input and is absent from the routed checkpoint.

The [RAM review](r1_direct32/ram_review.md) matches the 130 warnings to split enables. The source-level regression caught a deliberately unequal write-enable fault. Prove equality or correct the implementation before release. Use the [coverage probe](../../hardware/r1_cloud/coverage.tcl) for PCIe clock roots and DRC object ownership. Missing or protected results still require evidence.

### Routed object review · 20 December 2026

All four read-only probes finished. The board decision remains **HOLD**.

- [FIFO data and pointers](r1_direct32/routed_fifo.md). Across 71 channels, 362 of 10,785 ignored delay estimates exceeded the original budget. All were HBM returns on 11 ports. Port 31 bit 186 took 3.643 ns against 2.222 ns. Review active, scoped payload constraints and reset behavior before release.
- [RAM connectivity](r1_direct32/routed_ram.md). The split enables share ordered inputs, but the exported LUT functions were empty. Connectivity alone cannot prove write equivalence.
- [Clock coverage](r1_direct32/routed_clock.md). The 35 sinks were identified. Protected shell behavior, 883 constant-clock exclusions and functional intent still need evidence.

## Timing recovery · 19 December 2026

**Board use remains on hold.** The recovered Vivado 2025.2 build `2026_12_18-145539` routed all 1,054,938 routable nets with zero routing errors. The audit exited 1 with `negative setup slack`. The placed and routed checkpoint hashes matched the read-only recovery source. The routed SHA-256 was `318cbf509639de674df2c242e5b0ecb9d02cb65f42b1b758b70f9d15ef8bffd2`. The archived synthesis and control logs and the input manifest matched the pre-crash copies.

| Same-clock paths | MHz | Setup ns | Hold ns | Failing setup endpoints |
|---|---:|---:|---:|---:|
| Core clk_hbm_ref | 100 | −1.864 | +0.004 | 3,276 |
| Main clk_main_a0 | 250 | −0.543 | +0.010 | 1,732 |
| HBM clk_out1_clk_mmcm_hbm | 250 | +0.002 | +0.010 | 0 |

Global TNS was −2720.260 ns. The worst core path ran from RAMB36_X6Y14 to distributed RAM at SLICE_X53Y414 across SLR0 to SLR1. Routing consumed 8.787 of 11.515 ns. The worst main-clock path spent 4.085 of 4.516 ns in routing. Its sampled paths shared a launch at SLICE_X116Y664. The 26 critical CDC findings include 12 DDR, 11 debug/JTAG and 3 masked entries. These still need review.

### Vector timing revision

The reports mask names. The RAM types, carry chains and synthesis log suggest SwiGLU argument generation and LOG normalization as candidates. The [executor](../../hardware/r1_exec/r1_exec.sv) now captures preload operands locally and advances their valid tags one cycle later. [SwiGLU](R1_SWIGLU.md) registers the memory operand and pipelines its shifted sums. The vector [PE](../../hardware/qwen_fixed/qf_pe.v) uses an eight-byte priority encoder. The scalar PE and all 32 readers retain their earlier behavior.

Yosys 0.69 on standalone SwiGLU with flattened generic logic reported 70 levels before, 70 with only the operand and sum changes, and 19 with the byte encoder. UltraScale+ mapping estimated 2,394, 1,787 and 1,854 logic cells respectively, with zero DSPs. A combinational SAT comparison of the old and new position encoders passed for every 64-bit magnitude. These measurements cannot establish routed slack. Verilator 5.046 passed the vector executor and 26 targeted tests.

The [audit](../../hardware/r1_cloud/audit.tcl) now requests up to 128 setup paths each for core, main and HBM before the global timing gate. Its success and failure branches passed a local Tcl stub test. Verify these reports in Vivado and identify main-clock endpoints before changing shared selection logic. No timing exceptions were added.

**Full local validation passed on 19 December.** The 41-file Vivado candidate archive has SHA-256 `f512f946454c1bf3f020184bc34eab7f4e04ecdab67c6eff9a781fe31d6af9c0`. Both replays used the vector revision. The [combined verifier](../../hardware/r1_parallel/direct_report.py) checked the following results.

| Simulation | Drain baseline clocks | Revised clocks | Increase |
|---|---:|---:|---:|
| System | 30,709,580 | 30,710,089 | 509 |
| ATG | 32,279,433 | 32,280,561 | 1,128 |

All 56 layer hashes and both full logits vectors matched the integer reference. The system output was byte-identical to the drain baseline. Both simulations returned tokens 692 and 151649 and matched the 32 expected per-port counters totaling 169,027,168 weight beats. ATG peaked at 32 concurrent readers and rejected both injected faults. The revised RTL still needs Vivado implementation and CDC review.

## Local board audit · 18 December 2026

**HOLD packaging and board use.** The directory `/dev/shm/r1-direct32-build.KhS7Kh/results` was empty at review. The adjacent `watch.log` contains sampled log tails. It shows synthesis starting at 10:38:30 UTC, a post-synthesis checkpoint command with literal `${TAG}`, and ImplCL physical optimization through 13:52:35 UTC (lines 592–594). Five monitor calls returned 255 from 13:53:45 to 13:58:25, then the observer stopped with a traceback. The build exit status is unknown. No routed checkpoint or final qualification reports were available.

The saved `placement/ImplCL.log.gz` records `build_tag` as `2026_12_18-103830`. The post-synthesis checkpoint path in `watch.log` line 125 confirms the tag. The SHA-256 of `cl_mem_perf.2026_12_18-103830.post_place.dcp` matches `placement/hash` (`f0a755c64ac8e9a9b017ee02feb4e3a4abbc6763d3cb9555c8fa50d9f3650579`). This verifies only the placement checkpoint.

The local Direct32 `campaign.json` records `watchdog_reason` as `wall_clock_cap_reached:210.0m>=210.0m`, `terminated_instance_ids` as `["i-0ba86c4f3bb186557"]` and `all_instances_terminated` as `true`. The operator marked `board/done` and stopped before packaging or AWS access. No AFI submission, bucket creation, F2 launch or physical measurements occurred in this attempt.

| Gate | Evidence and outstanding checks |
| --- | --- |
| Build identity and vendor tests | The separately saved `placement/placement.tgz` contains SynthCL.log with R1_VECTOR, R1_SHORT, R1_BANKS=16, R1_DIRECT32, R1_SHARED and R1_HBM32, the generated source hashes and control.log with one write, four reads, converter release and control PASS. The newer reset revision and registered drain need fresh vendor qualification together. |
| Route and DRC | No final route status, DRC or congestion report. Place 46-14 warned of high congestion (line 363). Vivado 12-795 reported an existing `pblock_CL` (140) and Chipscope 16-3 could not debug DDR AWID bits 8 and 9 (154–155). Resolve their impact against the routed design. |
| Timing and clocks | Vivado 12-4739 found no valid source objects for a multicycle exception (112, selector truncated). Review exception coverage and ignored constraints, unconstrained paths, missing or constant clocks, clock interactions, global and core setup/hold slack and failing endpoints, pulse width slack and pending checks. All remain unknown. Verify R1 100 MHz (10 ns) and H0 HBM 250 MHz (4 ns) on the implemented clock tree. |
| CDC and resets | No detailed CDC report. Check both HBM stack resets, synchronized release in each domain, ready and FIFO crossings. Physopt 32-1483 reports unsuccessful edits on an AW FIFO read-reset net (402, 405, 407). These messages establish neither a CDC violation nor reset safety. |
| Placement and resources | Require physical mapping of all 32 readers to their intended HBM ports, stack locality and crossing review, hierarchical LUT, FF, BRAM, URAM and DSP utilization, R1 RAM write-enable checks and explicit zero DSPs under R1. No routed values are available. |

### Replay verification

Re-ran `.venv/bin/python -m hardware.r1_parallel.direct_report /dev/shm/r1-direct-run/vector-full /dev/shm/r1-strong/gold.json`. The result matched `validated.json`. The ATG Verilator file list contains `-DR1_VECTOR -DR1_SHORT -DR1_BANKS=16 -DR1_PARALLEL -DR1_DIRECT32` and the recorded command includes `-DR1_HBM32`. These verify the ATG configuration only. The [build script](../../hardware/r1_cloud/build_hbm32.sh) does not explicitly check `R1_VECTOR`. The replay's `checkpoint` field is a pinned model identifier, separate from the Vivado DCP digest.

The system matched 28 ordered layer hashes per decision and both 151,936-element int64 logits hashes and argmax tokens. ATG independently reported the same tokens and rejected ROM and weight errors at clocks 11 and 102,415. The gold file SHA-256 was `3d110b90712ea474f069e1435ec080a70b7488b6dbe84ee15d1e5106a051c41d`.

| Token | Full logits SHA-256 |
| --- | --- |
| 692 | `247622e918d001e2ab3acfb57b7a9630fe88e48348cfc847390172025f15accb` |
| 151649 | `64318dd65920bb866becd174b6c420a011f96886f60147eea6bd70627d0eae40` |

Both logs contained exactly one ordered counter per port. Ports 0–15 each delivered 5,433,524 beats, 16–23 each delivered 5,132,020 and 24–31 each delivered 5,129,328. The sum was 169,027,168 per run. The system drained with 7,168 KV writes and 10,752 reads. Its 0/16/24/32 active-port histogram was 25,263,309 / 301,504 / 2,692 / 5,129,328 clocks. This sums to 30,696,833 clocks and reproduces the beat total when weighted by width. ATG peaked at 32 ports over 32,267,087 clocks. Its 5,433,524 parallel clocks count any width above one.

## Registered Direct32 result pipeline

The first post-placement report for tag `2026_12_18-103830` showed −5.139 ns setup slack. The first reported path contained RAMD32, seven CARRY8s, three data crossings between FPGA regions and a synchronous reset endpoint. Estimated wiring accounted for 12.685 ns of 14.297 ns data delay. Vivado concealed the signal names. The last saved physical optimization estimate was −4.909 ns. Neither number describes the new RTL.

The [single-bank check](../../hardware/r1_parallel/bank_map.sh) with Yosys 0.69 traced the previous longest generic logic path from row selection through rescaling and fault detection into the sticky error register. That makes it a candidate for the long FPGA path. The original report does not establish the correspondence. This check operates on one bank with GROUPS=1. It does not change the 16-bank, 32-interface execution configuration.

[The new drain](../../hardware/qwen_hbm/hbm_bank.sv) uses the completed accumulators directly. Each Direct32 bank owns exactly one group and holds its final sums and scales through drain. The four stages register row selection, magnitude and shift, rescaling, then signed data and overflow. Backpressure holds every stage. The bank only retires on the last accepted output. Other configurations keep the multi-group result queue. In the same pre-mapping Yosys check, the longest logic path changed from 22 operations to 20 and now starts at long_row. Operator counts cannot predict routed frequency.

[Paired projection tests](r1_direct32/drain_waves.txt) matched the old output hash for 4,352 values including stalls, short waves, reuse and depth 8,960. Each unstalled wave adds four clocks, with peak delivery still 32. The [standalone test](../../tests/test_r1_drain.py) covers 2,016 signed values, rounding, saturation, overflow alignment, backpressure and reset during a stall. The original projection and replay sections below retain the pre-drain measurements.

### Registered drain validation · 18 December 2026

**Local replay passed. Packaging and board use remain on hold.** The [validation record](r1_direct32/drain_validation.txt) covers the revised vector run in `/dev/shm/r1-drain.JE4mWm`. Both initial builds hit disk quota errors. The completed retries passed [direct_report.py](../../hardware/r1_parallel/direct_report.py).

| Two decisions in simulation | Original vector clocks | Registered drain clocks | Added clocks |
|---|---:|---:|---:|
| System | 30,696,833 | 30,709,580 | 12,747 |
| ATG | 32,267,087 | 32,279,433 | 12,346 |

The system matched all 56 layer hashes and both full logits hashes against the pinned oracle. Its 3,119,104-byte output matched the original vector file byte for byte. Both replays returned 692 and 151649 and matched all 32 port counts for 169,027,168 beats each. Only the zero-delivery bin grew in the system histogram. ATG rejected the injected ROM error at clock 11 and weight error at 102,415.

**Stability and fault alignment.** In the one-group path, the last send leaves ACTIVE. No further send changes the scale. In [tile_bank.sv](../../hardware/qwen_hbm/tile_bank.sv), the final valid accumulation updates `acc` as `done` asserts. The scale pipeline continues clocking the same value into `f5`. Completion raises `ready_count` before the first selection. Occupancy prevents early finish during pipeline fill. The six-bit issue counter stops at 32 and the parent advances the row only on acceptance, releasing the slot on row 31.

A valid stall freezes issue, data, sign, overflow and valid bits together. The final stage samples `valid[2] && overflow_q` alongside the corresponding signed result. The parent qualifies this fault with `out_valid` and latches it in `bad` even before acceptance during a stall. Reset clears validity and the drain fault. The standalone and Direct32 tests passed all eight cases. The saved Direct32 overlay test also passed control and native traffic checks with asynchronous FIFOs and synchronized ready and reset inputs. Vendor CDC and reset review remain open.

| Single bank, Yosys 0.69 | Original | Registered drain |
|---|---:|---:|
| Generic path length before mapping | 22 | 20 |
| Estimated logic cells | 31,245 | 31,155 |
| LUT1–6 | 41,264 | 40,969 |
| FDRE + FDSE | 12,788 | 13,067 |
| RAM32M16 | 207 | 47 |
| RAMB36E2 / URAM288 | 16 / 10 | 16 / 10 |
| DSP48E1 / DSP48E2 | 0 / 0 | 0 / 0 |
| Total mapped cells | 62,059 | 62,057 |

Both maps passed structural checks with the same 106 port width warnings. The longest generic path moved from `row[4]` → `bad` to `long_row` → `state[2]`. These single-bank results leave full-design utilization and routed timing unmeasured for this revision.

## Work partition

One projection command assigns 512 consecutive output rows to 16 banks. Each bank computes 32 rows, using two dedicated 256-bit weight ports. All banks load the same activation vector. They retain it across waves of the same projection. Each lane accumulates its row in the original column order. This avoids a cross-bank sum and preserves integer rounding. Only eight banks participate for 256-row K/V projections and the last gate and up waves. Twelve banks handle the last 384 vocabulary rows. Inactive banks discard their preloaded activations at launch.

This changes the earlier proposal to split 128 rows into 16 smaller groups. The existing 32-row packing already provides contiguous reads and avoids repacking individual 14-bit fields. The [host layout](R1_PACK32.md) stores each group once. Padding between waves reserves local addresses for the smallest tail. Physical locality inside the HBM switch still needs verification.

[The scheduler](../../hardware/r1_parallel/bank.sv) broadcasts one activation per accepted preload clock. The existing streamers double buffer bursts. Each [port adapter](../../hardware/r1_f2/direct32.sv) retains up to eight ID and length entries. The physical side uses a single ID per port and returns in order. Each bank can run ahead to its local result queue. The shared scratch RAM still accepts one output row per clock, so the drain is serial.

## Matched projection benchmark

[Raw counts and matching output hashes](r1_direct32/waves.txt) · [Test driver](../../hardware/r1_parallel/waves.cpp)

| Depth | Output rows | Four readers | 32 readers | Ratio | Ratio with stalls |
|---:|---:|---:|---:|---:|---:|
| 1,536 | 1,024 | 26,720 | 4,414 | 6.05× | 5.66× |
| 1,536 | 256 | 6,680 | 1,951 | 3.42× | 3.31× |
| 1,536 | 384 | 10,020 | 2,079 | 4.82× | 4.58× |
| 8,960 | 512 | 74,324 | 10,020 | 7.42× | 7.29× |

The columns count simulated clocks from command launch through ordered drain, excluding initial activation preload. Each case uses real packed weights and identical synthetic signed activations. All 4,352 outputs across both schedules matched byte for byte. The reference is the two-bank, four-reader RTL at its logical memory boundary. The test excludes shell, crossing and physical HBM. The fast model returns the first beat one clock after request. The stress model introduces a 32-clock delay, deterministic request and data gaps, and output stalls. On the 512-row down projection all 32 ports delivered together on 7,842 of 10,020 clocks in the fast model. The other clocks include launch, buffering and drain. These ratios do not predict full-model throughput.

The independent [adapter test](../../hardware/r1_f2/check_direct32.cpp) exercised continuous transfers, randomized stalls, resets and injected protocol faults. The full-size host mock checked every window against the Python layout. The pinned two decisions should deliver 5,433,524 beats on each port 0–15, 5,132,020 on 16–23 and 5,129,328 on 24–31. The host checks each count in addition to the mask and total.

## Parallelizing the rest of the layer

The [earlier trace profile](R1_PROFILE.md) identified two serial loops. With R1_VECTOR=1 the executor feeds one activation each clock into the log pipeline and consumes the results in order. A separate [SwiGLU pipeline](R1_SWIGLU.md) interleaves eight independent elements to hide arithmetic latency. The integrated SwiGLU test dropped from 358,404 to 44,815 clocks while matching all 17,920 CPU outputs. This optional path adds hardware. The directed executor test passed at 10,383,652 clocks versus 10,930,912 for R1_SHORT alone. This test uses a single bank, synthetic inputs and the complete vocabulary sweep. The separate [silicon array](R1_ARRAY.md) explores spatial reuse across output rows.

### First-layer comparison

For the BOS input the [vector executor](r1_direct32/vector.txt) finished layer zero at clock 509,125. The [scalar Direct32 replay](r1_direct32/scalar.txt) reached the same boundary at clock 1,022,595. Both produced the reference SHA-256 `2dc85931d2dafc46c4be91e754d13e1aa1b1882ac8fe0dcd5cbe0852fb70a5ba` for the 1,536-word residual vector. At equal frequency this is **2.01×** for that layer. The vector run accepted 2,561,856 weight beats. It used all 32 readers together on 77,366 clocks, or 61.3% of the 126,144 clocks spent in projection bank states.

RMS normalization and post-attention normalization now account for 93,807 clocks each, or 36.9% of the vector layer combined. Rotary position encoding adds 80,870 clocks. These are the next candidates for pipelining. Check bit equality before relaxing any reduction order.

## Full two-decision replays

The [scalar](r1_direct32/system_scalar.txt) and [vector](r1_direct32/system_vector.txt) Direct32 system runs took 59,484,729 and 30,696,833 clocks respectively, a **1.94×** speedup at equal clock frequency. Both matched all 56 layer outputs and both full logits vectors against the reference. Both output files had SHA-256 `ba8f1e047a5e46814e05c0eafc11ead991a19dabaec359316c1726b73e30b17a`. All 32 readers delivered together on 5,129,328 clocks in each run. The vector run had zero weight deliveries on 25,263,309 clocks, which includes work that needs no weights.

The [scalar Direct32 ATG](r1_direct32/atg_scalar.txt) passed in 61,055,009 clocks. Moving from four readers to scalar Direct32 gave 1.72× in this replay, including the changes to bank count, lane count and weight layout. Enabling vector compute on Direct32 added another 1.89×. Both Direct32 runs delivered the same 169,027,168 beats with identical per-port counts and 5,433,524 parallel clocks.

The [vector ATG](r1_direct32/atg_vector.txt) passed in 32,267,087 clocks with tokens 692 and 151649, 169,027,168 weight beats and both injected faults rejected. Against the [four-reader ATG](R1_HBM32.md) at 104,835,546 clocks, that is **3.25×** in simulation including the compute changes. At an assumed 100 MHz this would take 322.67 ms for both decisions. Physical throughput and timing remain unverified. The [validator](../../hardware/r1_parallel/direct_report.py) checks each port count and the system concurrency histogram.

## Reproduction

Use an executable scratch directory. Start from the repository root. The image contains the two pinned channels and manifest. The fixture contains constants.bin and gold.json. Run the scalar path first. Repeat with R1_VECTOR=1 and a separate scratch directory for the vector result.

```bash
export R1_PAGED=1 R1_SHARED=1 R1_SHORT=1 R1_BANKS=16 R1_VECTOR=0
python3 -m hardware.r1_parallel.pack32 "$image" "$ports"
bash hardware/r1_parallel/waves.sh "$scratch/waves" "$image" "$ports"
bash hardware/r1_f2/check_direct32.sh "$scratch/adapter"
R1_HBM32=1 R1_DIRECT32=1 bash hardware/r1_f2/check_host.sh "$sdk" "$scratch/host" "$image" "$fixture"
bash hardware/r1_system/build.sh "$scratch"
"$scratch/obj/Vr1_system" "$ports" "$fixture/constants.bin" "$scratch/out.bin" 1 2 >"$scratch/full.log" 2>&1
R1_DIRECT32=1 bash hardware/r1_f2/atg.sh "$scratch/atg" "$ports" "$fixture" >"$scratch/atg.log" 2>&1
.venv/bin/python -m hardware.r1_parallel.direct_report "$scratch" "$fixture/gold.json"
bash hardware/r1_parallel/layer32.sh "$scratch/layer" "$ports" "$fixture"
bash hardware/r1_parallel/map32.sh "$scratch/map"
```

For offline HDK preparation use `python3 -m hardware.r1_cloud.prepare "$hdk" direct32` on a fresh pinned checkout. The existing Vivado build script accepts direct32 as an optional third argument. The board script requires both R1_HBM32=1 and R1_DIRECT32=1 for this variant. Never load direct weights into the older image. Check the direct signature, timing, clocks, CDC, routing and physical mapping before any board benchmark.
