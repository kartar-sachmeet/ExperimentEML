# Round 2 independent audit of CertiMath-HW KT-2

28 December 2026 · Codex auditing Claude’s Track 1 · [Machine-readable evidence](AUDIT_R2_TRACK1_CODEX.json)

**PASS for both registered gates.** All three frozen subjects satisfy their Lean bounds. Both area and delay improve on 3/3 pairs at global route and again at detailed route. The threshold was 2/3. KT-1 already exposed the ordering. The [preregistration](../../experiments/certimath_flatten/PREREG_KT2.md) names OpenROAD without fixing a stage and has no independent timestamp. Neither choice of stage changes the verdict.

## Lean and adversarial checks

I imported all 147 Track 1 compiled modules directly into Lean 4.19.0, enumerated their declarations, printed each theorem type and ran `#print axioms` on all 2,449 theorems, including generated lemmas. The JSON records module counts, public statements and the transcript hash. This checks the imported environment. It does not replay every proof from source.

| Dependencies | Theorems |
|---|---:|
| None | 250 |
| propext | 1,745 |
| propext and Quot.sound | 358 |
| propext, Classical.choice and Quot.sound | 96 |

No theorem depends on a custom axiom, `sorryAx` or `Lean.ofReduceBool`. The sources contain no `native_decide`. Lean also lists 28 unsafe compiler specializations as axiom declarations. None appears in the proof dependencies. The six real-error claims, multiplier, reciprocal and composition each use the permitted three.

I checked the embedded strings against disk and the indexed symbols against their little-endian ports. The positive proofs require parsing and equality to the evaluation DAG, so the parser’s default zero on failure cannot justify the bounds. The 24-bit checks cover all 256 high bytes, including the last chunk. The only scalar input premise is the specified word width. Rsqrt decodes the high bit as a factor of two and the low 15 bits as the fractional part of a mantissa starting at one.

Softmax covers every eight-tuple of unsigned 16-bit scores and every lane. Its reciprocal theorem is restricted to [65,536, 524,288], inclusive. The composition discharges that range internally. Maximum, subtraction, summation and wiring use Lean naturals. There is no complete Softmax AIG or separate routed theorem.

- All nine planted faults reproduced. Six valid corrupted circuits failed a numeric chunk. Three symbol swaps failed the expected port map. A swap is syntactically valid.
- The 21 original malformed controls and seven new malformed strings were rejected. New cases include an invalid comment marker, an extra numeric row, duplicated symbol index, nonzero latch count, wrong maximum, illegal output and reordered input literals. Text after a standalone comment marker remains legal.
- The packed comparison rejected cross-lane borrowing, a reserved operand bit and a reserved difference bit. A valid close pair passed.

## Synthesis and arithmetic

I ran Yosys 0.69 from the six original RTL files, Recip20 and the hierarchical KT-1 Mul19. All eight ASCII AIGER files matched byte for byte, as did the six archived mapped Verilog files. Reimporting both arms at both stages gave 12 further byte matches. The JSON records source paths and SHA-256 values. The Verilog and Liberty translation remains trusted.

An independent simulator used Python integer bit planes and extended-precision arithmetic across every input of each scalar benchmark and each numerical mutation. All six fault counts agreed. I rechecked endpoints and the worst observed inputs at 80 decimal digits.

| Function | Proved arm maximum ULP at input | Unpruned maximum ULP at input | Limit |
|---|---:|---:|---:|
| Exp16 | 0.752691 at 2715 | 0.748422 at 34 | 0.765625 |
| Rsqrt16 | 0.930205 at 1903 | 0.921856 at 1396 | 1 |
| Exp24 | 1.591389 at 62203 | 1.598221 at 35316 | 2 |

Recip20 matched integer floor division throughout its claimed interval. Mul19 matched 65,536 sampled pairs. Eight directed Softmax vectors had a maximum observed error of 1.001710 ULP or less. The universal multiplier and Softmax results come from Lean.

## Physical evidence

I reparsed six OpenSTA logs, twelve completed OpenROAD logs, four interrupted logs and four driver summaries. I compared the Tcl against KT-1 through the reporting commands and normalized only design names and paths between arms. I did not rerun placement or routing.

| Benchmark | Global area / delay ratios | Detailed area / delay ratios | Global buffers, proved / baseline | Detailed buffers, proved / baseline |
|---|---|---|---|---|
| Exp16 | 0.9219 / 0.9439 | 0.9213 / 0.9311 | 145 / 170 | 141 / 168 |
| Rsqrt16 | 0.9250 / 0.9522 | 0.9260 / 0.8880 | 150 / 175 | 150 / 173 |
| Exp24 | 0.8675 / 0.9513 | 0.8665 / 0.9413 | 393 / 472 | 392 / 479 |

All repair summaries show zero resizes. Both arms use the same typical IHP corner, sg13g2_buf_4 input driver, 0.05 pF output load and zero I/O delays. Timing is unconstrained maximum combinational arrival. Power is vectorless. OpenROAD increased requested density from 0.60 to 0.74 except on proved Rsqrt16 and Exp24, which used 0.73.

The interrupted Exp16 baseline logged 3,564 violations. Both detailed arms moved to zero track offsets. Each completed detailed run read extracted parasitics, ended at zero reported violations and produced an empty DRC report. Each emitted ten DRT-0349 warnings about skipped enclosure rules. These results support a relative comparison only. They establish neither foundry signoff nor a measured energy advantage.

## Corrections and validation

The ledger previously accepted empty axiom evidence and compared rounded ratios. It now requires complete named axiom results, checks subject hashes against preregistration and scores raw metrics. The report corrects Exp24 global area rounding and qualifies timing, density, DRC, memory and trust boundaries. These corrections leave both gates unchanged.

All 16 Track 1 tests passed in two batches, with no skips. All 10 tool-index unit tests passed. The repository index check reports stale entries across tracks. The shared index was outside the permitted write scope and remains unchanged by this audit.
