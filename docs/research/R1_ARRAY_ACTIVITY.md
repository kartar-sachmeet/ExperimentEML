# Workload power for the repaired 256-row arrays

**20 December 2026.** Log8 used an estimated **7.47% less energy per dot** than INT8 on this matched matrix replacement and 32-vector replay. Log8 also used 41.41% less estimated energy than the bounded BF16-input Q14 implementation. All three arrays ran for the same 785 cycles at 200 MHz. The [Log8 and INT8 records](../../hardware/r1_tile/array_activity.json) and [BF16 record](R1_ARRAY_ACTIVITY_BF16.json) include SHA-256 digests of the fixture inputs, golden outputs, full traces and coverage reports.

| Repaired direct array | Internal mW | Switching mW | Leakage mW | Total mW | pJ per dot |
|---|---:|---:|---:|---:|---:|
| [Log8](../../hardware/r1_tile/array_activity_log8.txt) | 110.959 | 64.903 | 10.661 | 186.522 | 89.368 |
| [INT8](../../hardware/r1_tile/array_activity_int8.txt) | 115.709 | 73.850 | 12.022 | 201.581 | 96.583 |
| [BF16-input Q14](R1_ARRAY_ACTIVITY_BF16.json) | 189.103 | 110.291 | 18.958 | 318.352 | 152.531 |

Most of the Log8 versus INT8 difference appears in combinational logic, which OpenROAD estimated at 80.68 mW for Log8 and 96.55 mW for INT8. Log8 sequential power was slightly higher at 63.09 versus 61.73 mW. The data cover one seeded workload and one reuse count. They do not establish an advantage across workloads or at equal model accuracy.

| Gate trace | Annotated signal pins including ports | Unannotated | Cell pins that toggled | Clock sinks checked |
|---|---:|---:|---:|---:|
| Log8 | 972,422 | 0 | 834,471 | 49,171 |
| INT8 | 1,130,700 | 0 | 1,034,448 | 49,171 |
| BF16-input Q14 | 1,697,901 | 0 | 1,371,525 | 81,939 |

All three scoreboards passed 8,192 warmup and 8,192 measured rows. All audited signal pins had known values. Reloaded SPEF reproduced setup and hold slack of +1.3613 and +0.0094 ns for Log8 and +1.4062 and +0.0248 ns for INT8 and +0.8548 and +0.0069 ns for BF16. All three electrical violation reports were empty.

## Measurement boundary

Use the [third Log8 repair](../../hardware/r1_tile/reports/array/log8-direct-eco.txt) and [repaired INT8](../../hardware/r1_tile/reports/array/int8-repaired.txt) at the same Nangate45 typical corner and 5 ns period. The [runner](../../hardware/r1_tile/array_activity.sh) checks the uncompressed route ODB and SPEF against the saved SHA-256 records. It exports the actual routed cells, including clock and hold buffers, using the tile export script with the routed checkpoint substituted. Yosys generates functional cells from the same Liberty library.

The [testbench](../../hardware/r1_tile/array_activity_tb.sv) uses [array_bench.fixture](../../hardware/r1_tile/array_bench.py) with seed 713. All three designs see the same real-valued inputs before format-specific encoding. The first matrix and 32 vectors initialize state. The trace covers replacement with the second matrix and replay of the same 32 vectors. Each matrix takes 256 write cycles, 512 scalar activation cycles and 17 cycles to finish draining. Unused activations are zero and the weight bus holds its last value. The sink is always ready. Each epoch checks the exact valid schedule, group order and 512 beats of 16 signed 32-bit results against its format's reference. There is no accuracy comparison between formats.

The measured 785 cycles span 3,925 ns and return 8,192 length-16 dot products. Multiply total mW by 3,925 ns and divide by 8,192 for pJ per dot, including the reload and drain. This models one specific reuse pattern. It excludes external memory, host transfers and encoding. A zero-delay logic trace misses delay-induced glitches. OpenROAD uses extracted interconnect and propagated clocks for the power estimate. This is a single-corner model for a seeded fixture, with no silicon measurement or system-level energy claim.

## Local reproduction

Run from the repository root with the project virtual environment, Icarus, OpenROAD, Yosys and zstd installed. The runner creates fresh directories under `/run/media/sachmeet/SSB/R1-20261220/array-power`, adding a random suffix when a mode directory exists. The original evidence is in `log8/`, `int8/` and `bf16/`. Each contains `result.json`, `gate.vcd.zst`, gate sources, fixtures, reports and the decompressed route inputs. The VCD hash covers uncompressed content. Trace dates and simulator log paths can differ on replay. Run one format at a time.

```bash
source ~/.local/share/r1-direct32/20261219-timing/env
source <(head -1 ~/.local/share/r1-array/20261218-log8-direct/env)
for mode in log8 int8 bf16; do
  hc run systemd-run --user --scope -p MemoryMax=11500M -p MemorySwapMax=0 -p CPUQuota=250% nice -n 15 ionice -c3 bash hardware/r1_tile/array_activity.sh "$mode" || break
done
.venv/bin/python -m pytest -q tests/test_r1_array_activity.py
```

The [final BF16 extraction](../../hardware/r1_tile/reports/array/bf16-repaired.txt) passed all local checks with +0.8548 ns setup and +0.0069 ns hold. Its vectorless estimate is 451.241 mW. Workload activity is a separate comparison. The [single-driver repair](../../hardware/r1_tile/bf16_final.tcl) changes only `_08203_/ZN` from AOI222_X1 to AOI222_X2. The old extracted load was 14.39 fF against 13.01 fF. The measured-parasitic trial cleared electrical checks at +0.857844 ns setup and +0.008578 ns hold. The fresh route kept all 467,384 SPEF nets and cleared the limit.

The [BF16 queue](../../hardware/r1_tile/bf16_activity_after.sh) waits for the repair's `verified.done` marker under `R1-20261220/bf16-final/results` on SSB, verifies the archive and builds a local record there. The runner uses that record until the reviewed report is published under `reports/array/bf16-repaired.txt`. It rechecks electrical limits, the extracted checks and both decompressed route hashes before generating a trace. The completed BF16 replay matched the period, cycles, row count, cell models and constraints. Its 796 ports compare with 660 for each byte format.

## Trace and parasitic checks

The [audit](../../hardware/r1_tile/array_activity.py) reconciles the full set of signal ports and cell pins from the ODB with the OpenSTA VCD annotation list. Literal bracket escapes in database names are removed for comparison, with a uniqueness check. The existing tile VCD reader then checks every expected pin, rejects X or Z on those pins, requires the exact trace duration and verifies 1,570 transitions on the clock input and each flop clock. A static known pin is covered even when it never changes.

The [power script](../../hardware/r1_tile/array_activity.tcl) reads the repaired SPEF and uses the constraints from `physical.tcl`. The runner compares the entire parasitic exception list against the original extraction. The prior checks identified 54,838 Log8 and 54,860 INT8 drivers without loads. Neither had partially annotated drivers. These parasitic records are separate from activity coverage. No timing exceptions or electrical waivers were added.
