# R1 at 64 weight bytes per clock

**Use 64 lanes for the first F2 integration.** In the two-decision simulation, 128 lanes saved 655,384 clocks (0.433%) while requiring 83,108 more logic LUTs, twice the UltraRAM and twice the logical weight ports. A clock reduction of 0.434% would erase that cycle advantage. Revisit this choice if sustained memory bandwidth increases or for a different workload. See [checked evidence](r1_fixed.json) and the [F2 rehearsal](R1_F2.md).

## Equal bandwidth

The [serial baseline](R1_SYSTEM.md) used 173,857,540 clocks. It also had a different attention engine, so its speed ratio includes both changes. Both new runs share attention and the same 64-byte ceiling.

| Two decisions | 64 lanes | 128 lanes |
|---|---:|---:|
| Simulated cycles | 151,235,569 | 150,580,185 |
| First token at cycle | 75,600,027 | 75,272,336 |
| Ratio to serial at equal frequency | 1.1496× | 1.1546× |
| Projection clocks | 88,135,865 | 87,480,537 |
| Other clocks | 63,099,704 | 63,099,648 |
| Cycles with queued weight data deferred | 84,501,130 | 84,501,130 |
| Sum of deferred cycles across ports | 169,002,260 | 506,932,056 |
| Cycles with response backpressure | 0 | 0 |
| Logic LUT1–6 | 133,671 | 216,779 |
| FDRE + FDSE | 33,614 | 59,101 |
| RAMB36E2 / RAMB18E2 | 674 / 6 | 706 / 6 |
| URAM288 | 20 | 40 |
| Mapped DSPs | 0 | 0 |

The testbench rotates the grant by bank every clock. Each stripe supplies at most one 32-byte response per clock. An unaccepted response retains its stripe until accepted. A bank without pending reads loses its slot. Address requests remain unconstrained. A deferred response can overlap useful work elsewhere, so these counters cannot be subtracted from elapsed clocks. This schedule differs from the [isolated tile estimate](R1_PARALLEL.md), which restarts slot timing for each tile. The cap is a simulation setting. Real memory arbitration, link latency and achievable clock remain unmeasured.

Both jobs started from BOS 151646, emitted 692 and then 151649, and matched all 56 layer hashes and both complete logit hashes against the independent integer reference. The two raw outputs and the verified earlier replay were byte identical. Each accepted 169,027,168 weight beats, wrote 7,168 KV beats and read 10,752 KV beats. All queues drained. The 64-lane system was mapped locally with Yosys 0.69 XCUP. The 128-lane resource record reuses the verified mapping because only the C++ driver changed for that configuration. These are core counts before shell integration and routing.

## Next performance experiment

The 64-lane bank delivered 95.89% of the weight ceiling during projection clocks. Outside projections, executor state 6 (RESPONSE) consumed 37,479,768 clocks, or 59.4% of the remaining work. State 5 (ISSUE) consumed 6,246,628. These aggregate counts show where to instrument next. Break response cycles down by opcode and dependency, then test overlapping independent operations. Require unchanged layer hashes, logits and tokens. Some arithmetic depends on previous results, so the entire wait count is not recoverable.

## Reproduce

Use the [pinned images and CPU oracle](R1_SYSTEM.md) and the local Verilator and Yosys environment. Run from the repository root.

```bash
hardware/r1_parallel/fixed.sh /dev/shm/eml-r1-image /dev/shm/r1-strong /tmp/r1-fixed-new
.venv/bin/python -m hardware.r1_parallel.fixed /tmp/r1-fixed-new /dev/shm/r1-strong/gold.json
.venv/bin/python -m pytest -q tests/test_r1_fixed.py
```

The script maps both configurations from scratch. The verifier expects the same 128-lane mapping as the archived Yosys version. The tests can run offline from the saved JSON alone.
