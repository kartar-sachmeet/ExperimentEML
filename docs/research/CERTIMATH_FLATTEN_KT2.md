# CertiMath-HW KT-2: flatten, then certify

28 December 2026. Scored against [PREREG_KT2.md](../../experiments/certimath_flatten/PREREG_KT2.md).
All numbers come from [CERTIMATH_FLATTEN_KT2.json](CERTIMATH_FLATTEN_KT2.json), which
`experiments/certimath_flatten/report.py` builds from the raw logs. Everything ran locally at $0.

## Verdict

| Gate | Result |
|---|---|
| Formal | **PASS.** 3/3 flat netlists proved, 9/9 planted faults rejected, parser hardened. |
| Commercial PPA | **PASS, 3/3 (needed 2/3), but not a new finding.** KT-1 had already measured these netlists, and the rerun reproduced its numbers exactly. |

**What is new.** A fully flattened Yosys+ABC netlist can be proved directly against `Real.exp` or
`1/Real.sqrt` in Lean's kernel. No `keep_hierarchy` boundaries are needed, so KT-1's 10-32% hierarchy area
overhead is not a cost of verification at these input widths.

**What it does not show.** The method also proved all three *unpruned* baselines. The area and delay gains
therefore come from the pruned arithmetic, not from verification. Verification costs nothing in area or delay
here; it does not improve them.

## 1. Proofs

Each theorem quantifies over every input and speaks about the bytes of the `.aag` file.

| Netlist | ANDs | Inputs | Proved bound | CPU-s | KT-1 cone proof, s |
|---|---:|---:|---|---:|---:|
| `exp16_r3_pruned_flat` | 3,215 | 2^16 | \|error\| ≤ 49/64 ULP vs `Real.exp` | 125 | 321 |
| `rsqrt16_pruned_flat` | 2,088 | 2^16 | ≤ 1 ULP vs `1/Real.sqrt` | 111 | 235 |
| `exp24_csa_flat` | 7,004 | 2^24 | ≤ 2 ULP vs `Real.exp` | 526 | 447 |
| `exp16` unpruned | 3,449 | 2^16 | ≤ 49/64 ULP | 127 | |
| `rsqrt16` unpruned | 2,234 | 2^16 | ≤ 1 ULP | 95 | |
| `exp24` unpruned | 7,976 | 2^24 | ≤ 2 ULP | 563 | |

- Each of the six real-error theorems depends on exactly `propext`, `Classical.choice` and `Quot.sound`. There is no `sorry`,
  `native_decide`, SAT solver or LRAT certificate.
- The largest recorded single-process RSS was about 10.6 million KiB. CPU times exclude the shared libraries, and were taken on a loaded machine.
- The KT-1 column is that report's recorded time, which may not be CPU time, so compare it only roughly. The flat
  proof looks cheaper at 16 bits and slightly dearer at 24.

**Method.** One kernel `Nat` holds 2^16 input lanes per wire. The kernel evaluates each AND gate once per
block of 65,536 inputs (256 blocks for 24-bit inputs), then checks an integer form of the specification on
every lane. Nothing is assumed about the netlist's structure.

**Limit.** This is exhaustive, so cost doubles with each input bit. It works at 16 to 24 bits and cannot
prove a 2^38-input multiplier; that still needs KT-1's cone method.

## 2. Negative controls

| Netlist | Gate polarity flipped | Output inverted | Ports swapped |
|---|---|---|---|
| `exp16` | 4,009 inputs out of spec | 65,536 out of spec | names do not match |
| `rsqrt16` | 31,202 out of spec | 65,536 out of spec | names do not match |
| `exp24` | 4,039,424 out of spec | 16,777,216 out of spec | names do not match |

- For the six gate and output faults, Lean proves that the faulty file is a valid netlist *and* that the
  specification check on it is `false`. These are numerical failures, not parse failures.
- The three port faults are rejected by the symbol check; they do not test numerics.
- All nine rejections depend on `propext` alone.
- The out-of-spec counts come from NumPy simulation, not Lean.
- The parser now accepts a file only if re-rendering the parsed netlist reproduces it byte for byte up to an
  optional comment section (`parseAag_canonical`). 21 malformed files are proved rejected. This closes the
  parser gaps found in the KT-1 audit.

## 3. Area and delay

IHP SG13G2 130 nm, typical corner, `flat_proved` / `unpruned_flat`. Both arms use
`sg13g2_buf_4` input drivers, 0.05 pF output loads and zero I/O delays. Delay is the maximum
unconstrained combinational arrival time. OpenROAD raised the requested placement density
of 0.60 to 0.74 except for proved rsqrt16 and exp24, which used 0.73. The scripts apply the
same settings to both arms. The preregistration names OpenROAD without specifying a route stage.

**Global route: the scored gate, KT-1's script through `report_power`**

| Benchmark | Area µm² | Ratio | Delay ns | Ratio | Power ratio |
|---|---:|---:|---:|---:|---:|
| `exp16` | 20,938 / 22,711 | 0.922 | 13.40 / 14.20 | 0.944 | 0.784 |
| `rsqrt16` | 13,321 / 14,401 | 0.925 | 6.70 / 7.04 | 0.952 | 0.810 |
| `exp24` | 45,619 / 52,589 | 0.867 | 14.68 / 15.43 | 0.951 | 0.812 |

**Detailed route: DRC and extracted parasitics**

| Benchmark | Area µm² | Ratio | Delay ns | Ratio | Power ratio | Final DRC violations |
|---|---:|---:|---:|---:|---:|---:|
| `exp16` | 20,909 / 22,696 | 0.921 | 14.11 / 15.16 | 0.931 | 0.804 | 0 / 0 |
| `rsqrt16` | 13,321 / 14,386 | 0.926 | 7.20 / 8.11 | 0.888 | 0.798 | 0 / 0 |
| `exp24` | 45,612 / 52,639 | 0.867 | 16.11 / 17.11 | 0.941 | 0.837 | 0 / 0 |

The ordering survives detailed routing on all three benchmarks. Absolute delays come out 5-15% longer than
KT-1's global-route estimates, so quote the routed figures.

- **Deviation.** Detailed routing uses tracks at offset 0, the grid in the LEF. KT-1's script puts tracks half
  a pitch away, off the cell pins. With those tracks, `exp16` unpruned still had 3,564 violations after the first
  iteration, and the runs were stopped. The archived aborted logs contain global estimates and no extracted timing.
  Both arms use the changed grid.
- **Not signoff.** There is no power grid, tap cells, fill, clock, hold check or second corner. Every detailed run
  skipped unsupported LEF58 enclosure rules with ten warnings (DRT-0349). Zero final violations covers the
  rules the router checked. Power and its ratios are vectorless estimates under assumed activity.
- `unpruned_flat` for `exp24` also uses a different adder structure, so that row is not pruning alone.

## 4. The proof carries over to the routed netlist

OpenROAD inserted 145 buffers in `exp16`, 150 in `rsqrt16` and 393 in `exp24` (global-route run) and resized no
cells. I re-imported the post-layout Verilog through
Yosys and the Liberty cell functions:

| Netlist | After global route | After detailed route |
|---|---|---|
| `exp16` | byte-identical to the proved `.aag` | byte-identical to the proved `.aag` |
| `rsqrt16` | byte-identical to the proved `.aag` | byte-identical to the proved `.aag` |
| `exp24` | byte-identical to the proved `.aag` | byte-identical to the proved `.aag` |

A byte-identical file means the existing theorem applies unchanged, with no second proof. Buffers disappear
when cells are mapped to AND gates, which is why this works. It would not hold after a step that restructures logic. The step from Verilog and
Liberty to AIGER is done by Yosys and is **trusted, not proved**.

## 5. Softmax over eight scores

`softmax8_error` holds for all 2^128 vectors of eight U4.12 scores:

> \|out_i / 2^16 − exp(s_i) / Σ_j exp(s_j)\| ≤ 33/2^18, about 1.26 × 10⁻⁴ (8.25 output ULP)

It composes three netlist theorems: `exp16`; a new flat 20-bit reciprocal (5,380 ANDs, exactly
`floor(2^34/x)` on [2^16, 2^19]); and KT-1's 19×19 multiplier, re-checked under the hardened parser. The
netlist proofs and composition took 1,824 CPU-s, with a largest single-process RSS of 12.3 million KiB, excluding `exp16`.

**This is not a verified softmax chip.** The maximum, the subtractions and the eight-term sum are Lean `Nat`
operations with no netlist, and the wiring between blocks is in the theorem, not in Verilog. The multiplier is
the cone-structured KT-1 netlist, not a flat one.

## 6. What has to be trusted

Lean's kernel, including its GMP arithmetic; the definitions of `parseAag`, `circuit` and `rsqrtInput`; Yosys
and the Liberty functions between Verilog and AIGER. Lean checks each stated proposition. Selection of the intended
file, port mapping, spec and reported metrics still requires independent checks.

**Provenance.** The pre-registration is not committed to git. Its file time (10:17) precedes the first KT-2
proof and routing logs, but nothing independent timestamps it. No literature check was done, so nothing here
is claimed as novel. See the [Round 2 independent audit](AUDIT_R2_TRACK1_CODEX.md).

## Reproduce

```bash
cd experiments/certimath_flatten          # Lean 4.19 + Mathlib, Yosys, OpenROAD, IHP PDK in /tmp
python3 flatcert.py Exp16Flat   exp16   artifacts/exp16_r3_pruned_flat.aag 2
python3 flatcert.py Rsqrt16Flat rsqrt16 artifacts/rsqrt16_pruned_flat.aag 2
python3 flatcert.py Exp24Flat   exp24   artifacts/exp24_csa_flat.aag 2
python3 flatcert.py Exp16Unpruned   exp16   artifacts/exp16_unpruned_flat.aag 2     # likewise rsqrt16, exp24
python3 controls.py Exp16Flat exp16 artifacts/exp16_r3_pruned_flat.aag             # likewise rsqrt16, exp24
python3 softmax8.py
python3 pnr.py gr && python3 pnr.py dr    # self-contained: reads artifacts/mapped/*.mapped.v and artifacts/IHP_rcx_patterns.rules
python3 report.py
cd ../.. && python3 -m unittest -v tests/test_certimath_flatten.py
```

Compiled proofs and logs live in `experiments/certimath_flatten/build/`, which git ignores. The tests fail,
rather than skip, if they are missing. `pnr.py` is self-contained (reboot-proofed to read the archived mapped
netlists in `artifacts/mapped/` and `artifacts/IHP_rcx_patterns.rules` instead of `/dev/shm`).
