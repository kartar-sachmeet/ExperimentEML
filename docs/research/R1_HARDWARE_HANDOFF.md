# R1 hardware handoff · 21 December 2026

[Start here](../../START_HERE.md) · [Project handoff](../../HANDOFF.md) · [Source and test routes](../TOOL_ROUTES.tsv)

**Next decision** — Take the paired Log8 + INT8 design through a selected shuttle's official flow. Keep Log8 alone as the fallback. Both fit the same 1×1 outline. The paired design lets us test both formats with the same controller, pins, clock and supply. No shuttle submission or chip measurement has occurred. Direct32 board release remains on hold.

## 1. Custom silicon · qualify the 16-term dot product

[Decision 1A, Log8 weight reuse](R1_CHIP_LOG8_REUSE.md) is a separate two-lane 1×1 candidate. Its [local archive](R1_CHIP_LOG8_REUSE.json) records 9,303 µm² (61%) before 4,775 ties, all 43 pins matched, zero antenna net/pin violations and a complete-CDL LVS match. Post-fill setup/hold at 25 MHz was +24.5670/+0.4218 ns TT, +12.5320/+0.9283 ns SS and +29.2278/+0.1551 ns FF with nominal RC. Expanded flat and hierarchical FEOL/BEOL DRC each reported zero violations. The shuttle harness, foundry rules and RC extremes remain open.

The 64-dot gate replay passed 1,933 cycles and estimated **347.99367 pJ/dot**. Identical bytes on the original layouts gave 245.11549, 376.05124 and 421.95216 pJ for Log8 only, paired Log8 and paired INT8 respectively. Reuse saved 22.59% of clocks but cost 41.97% more energy than Log8 alone. Keep these separate from the 128-dot real-input estimates below.

The [SKY130HD test chip](R1_CHIP.md) accepts 16 encoded operand pairs and returns a signed Q14 sum. It exercises the arithmetic used in larger designs. Running the language model requires a separate system.

| Final 1×1 preview | Area before fill | Setup / hold at 25 MHz | Layout matches schematic | Flat / hierarchical violations |
|---|---:|---:|---|---:|
| Log8 only | 4,457 µm² | +24.9798 / +0.1203 ns | Yes | 0 / 0 |
| Log8 + INT8 | 9,932 µm² | +25.5027 / +0.1263 ns | Yes | 0 / 0 |

Use the [final GDS hashes and check results](R1_CHIP.json). On SSB, start at `R1-20261220/prototype/`. The two preview GDS files match the final layouts. Use `hierarchical/final-results/` for the completed reports and `hierarchical/r1-final-*-1x1.tgz` for the corresponding logs. The earlier snapshot predates the hierarchical results. The unfilled `r1fit` archives retain 126 and 254 violations for the two 1×1 trials. Adding well and substrate connections resolved the mismatch. Preserve those failed controls separately.

1. Select the shuttle and pin its toolchain, process kit and harness. Rebuild from the [wrapper](../../hardware/r1_chip/tt_um_r1_dot.sv) and [arithmetic lanes](../../hardware/r1_local/pe.sv) in a fresh directory. Check actual I/O delays and power connections. The local trial used an experimental power mesh and skipped unsupported LEF58 rules.
2. Repeat extraction and timing across required process, voltage and temperature corners. Check tap spacing, density, fill, antenna, geometry and layout connectivity. Archive the official precheck output against the exact submission layout.
3. Prepare a board driver with the [host vectors](../../hardware/r1_chip/host.py). Check mode, completion and count before accepting a result. Alternate formats on identical real inputs and record idle and active energy separately.

## 2. Energy experiment · keep the workloads separate

The [256-row Nangate45 study](R1_ARRAY_ACTIVITY.md) estimates **89.37, 96.58 and 152.53 pJ** per 16-term dot for Log8, INT8 and the bounded BF16-input implementation with Q14 arithmetic. Log8 saved 7.47% versus INT8 and 41.41% versus BF16 on 8,192 dots at 200 MHz. This replay includes serialized weight reload. The [early reload experiment](R1_RELOAD.md) has separate cycle results.

On the paired SKY130 preview, Log8 instead cost **417.57 pJ** versus **408.67 pJ** for INT8, 2.18% higher. Both lanes receive clocks during the pin-driven test. The designs differ in process, parallelism, controller and reuse. Both studies use single-corner gate activity estimates. A useful follow-up is to vary weight reuse and input distributions while keeping each comparison on the same design.

## 3. FPGA · close Direct32 signoff before board testing

**Track A · 21 December.** Take [Direct32 Log8 v2](R1_DIRECT32_LOG8_V2.md) into local timing evaluation. Two-column issue and streamed RMSNorm, RoPE and DOWN encoding reduced the system replay to 12,781,179 clocks and ATG to 14,639,573 with unchanged tokens and weight traffic. The four-context result covers one isolated bank. Stage `direct32_log8_v2` for the K2 and vector design with OCL signature `0x4c384432`. The loader has local mock coverage. Board release remains on hold.

**Decision 2A · 21 December.** Use [Direct32 Log8](R1_DIRECT32_LOG8.md) for the next local projection experiments. The Log8 image uses 96,672,352 physical weight beats for two decisions, down 42.81%. The system matched all 56 layer hashes and both logits vectors in 30,725,720 clocks. ATG took 32,296,041 clocks. Both single-bank UltraScale+ mappings used zero DSPs. Keep the 14-bit layout as the control. The Log8 signature is `0x4c384431` and requires the Log8 host mode. Stage `direct32_log8` with guarded reset and wide scratch. Keep board release on hold pending the Log8-specific audit, vendor reset tests and measured hardware evidence.

The [Direct32 replay and route](R1_DIRECT32.md) reached 32 simultaneous readers. Two decisions took 30,710,089 simulated system clocks and 32,280,561 clocks in the traffic-generator test. The saved build `2026_12_19-101811` passed constrained 100 MHz core timing with +0.048 ns setup and +0.001 ns hold. The [earlier 50 MHz board run](R1_CLOUD.md) used a different image and flagged a denied command. Direct32 throughput on a board remains unknown.

Use the [21 December staging options and strict audit](R1_DIRECT32.md#local-signoff-preparation--21-december-2026) for the next candidate. Physical closure remains open.

1. Preserve the checkpoint. On a copy, inspect [FIFO timing](r1_direct32/routed_fifo.md). False path 283 masks 71 payload constraints across 10,785 endpoints. The ignored-delay screen flagged 362 estimates. A separate uniform 2.222 ns stress test produced 340 negative paths, 306 on ports 28–31. Start placement work there. Verify the original scoped constraints are active and unrelated exceptions unchanged.
2. Integrate and test [supervised reset recovery](r1_direct32/reset_candidate.md) with vendor FIFOs. Resolve [scratch RAM enable warnings](r1_direct32/ram_review.md) or qualify the [replacement](r1_direct32/scratch_candidate.md) in the full design. Close clock coverage and crossing reviews.
3. Require a fresh routed review before packaging. On hardware check command status, readback, all 32 port counters, logits and tokens before reporting bandwidth or latency.

## Local restart checks

From the repository root with Icarus and the project Python environment available, run the following. These checks exercise the host, replay and array evidence. Physical reproduction requires the tools and inputs listed in the linked studies.

```bash
python3 scripts/tool_index.py r1-chip
.venv/bin/python -m pytest -q tests/test_r1_chip_host.py tests/test_r1_chip_replay.py tests/test_r1_chip_reuse.py tests/test_r1_array_activity.py
python3 scripts/tool_index.py --check
```
