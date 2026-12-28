# A hardware exp unit with a Lean-checked error bound: feasibility and plan

26 December 2026. Local work only, $0. Spike sources: [experiments/proved_exp_unit](../../experiments/proved_exp_unit/run.sh).

## Answer

**Feasible for a small fixed-point unit. Not yet shown for a wide one.**

- An 8-bit unit is proved end to end: Verilog, standard-cell netlist, AIGER text, integer function, `Real.exp`. The Lean kernel checks every step after the AIGER text. The axioms are only `propext`, `Classical.choice` and `Quot.sound`.
- A 16-bit unit (two tables and a 19 × 19 multiplier, 4,864 AND gates) is proved the same way, within 49/64 of one output step.
- The open risk is a circuit too wide for truth tables. That needs a proof about a multiplier netlist for all operands, and it has not been attempted. It is milestone 1, and failure there stops the project.
- For a 16-bit single-input unit alone, exhaustive testing is cheaper and nearly as convincing. The proof pays off only through composition (section 4).
- The broad idea is old. HOL work from the 2000s verified a gate-level `exp` against a formal specification. The gap is narrower than the brief suggested (section 6).

## 1. What would be proved

### The unit

| Item | Choice |
|---|---|
| Input | `x`, 16-bit unsigned, U4.12. It represents `d = x / 2^12`, so `0 ≤ d < 16` |
| Meaning | `d = max score − score`. Softmax only needs `exp(−d)` with `d ≥ 0` |
| Output | `y`, 17-bit unsigned, U1.16. Exactly 1.0 is representable and `x = 0` returns it |
| Error | `abs(y / 2^16 − exp(−x / 2^12)) ≤ (49/64) · 2^-16` for every input |
| Overflow | Impossible: `exp(−d) ≤ 1` |
| Underflow | Rounds to 0, inside the same absolute bound |
| Special values | None. Fixed point has no NaN, infinity or signed zero |

The statement in Lean, from [Link16.lean](../../experiments/proved_exp_unit/Link16.lean):

```lean
theorem exp16_error (x : ℕ) (hx : x < 2 ^ 16) :
    |(circuit aag16 x : ℝ) / 2 ^ 16 - Real.exp (-(x / 2 ^ 12))| ≤ 49 / 64 / 2 ^ 16
```

`circuit aag16` is the netlist text parsed and evaluated inside Lean, not a model written by hand.

A wider difference bus (`d ≥ 16`) should saturate to `y = 0`. This adds no error beyond the bound, because `exp(−16) ≈ 1.13e-7` is below `(49/64) · 2^-16 ≈ 1.17e-5`. The saturation logic is not in the spike.

### The datapath

`exp(−x/2^12) = exp(−hi/16) · exp(−lo/4096)`, where `hi` and `lo` are the two bytes of `x`. That is two 256-entry tables with 18 fraction bits, one 19 × 19 multiply and one rounding. It needs no reduction by `ln 2`, no polynomial and no shifter, so the proof has only table error and rounding.

### What softmax gets from it

[Softmax.lean](../../experiments/proved_exp_unit/Softmax.lean) proves this for any number of inputs `n`:

> If each unit is within `δ`, all outputs are non-negative, and the largest score gives exactly 1, then each softmax output is within `(n + 1) · δ` of the true value.

It assumes exact subtraction and exact real division. The divider's rounding and score quantisation still need their own terms.

| n | (n + 1) · δ with δ = (49/64) · 2^-16 |
|---:|---:|
| 8 | 1.05e-4 |
| 64 | 7.6e-4 |
| 4096 | 4.8e-2 |

The absolute-error format is therefore reasonable for small `n` and weak for long attention rows. A *relative* error bound would give a softmax bound that does not grow with `n`, but it needs a shifted (block or floating) output. That is a later format decision, listed as an open question.

## 2. Linking the Lean statement to the circuit

| | A. Lean HDL emits Verilog | B. Import the Yosys netlist into Lean | C. External equivalence checker |
|---|---|---|---|
| How | Write the unit in Sparkle, synthesize Verilog | Yosys maps to gates and writes the netlist. Lean parses it and proves it equals the integer function | Export the integer function as Verilog, compare with the RTL using Yosys `sat`, EQY or a commercial tool |
| Trusted | Lean kernel, the emitter and its optimiser, printed text, all synthesis | Lean kernel, Yosys's readers and AIGER writer, cell functions in the Liberty file | Lean kernel, exporter, Verilog reader, checker and SAT solver, all synthesis after the check |
| Synthesis (`synth`, `abc`) trusted? | Yes | **No**, if the *mapped* netlist is imported | Yes, unless the mapped netlist is checked |
| Maturity | Active. The README says general compiler correctness "is not finished" and that large arithmetic circuits are mostly refused | AIGER is a stable format. The spike's importer is new and small. Axilicon and Saltworks do the same kind of import | Most mature. Multipliers are hard for SAT |
| Licence | Sparkle Apache-2.0 | Yosys ISC. Saltworks Apache-2.0. Axilicon has no detected licence, so do not copy it | Yosys and EQY ISC. HECTOR is commercial |
| Fits Lean 4.19.0 | No. Sparkle is pinned to 4.36.0 | Yes | Yes |

LeanHardware (MIT), TheoremV and Rtl2lean also translate RTL into Lean. No public code was found for the last two. I read their abstracts and parts of the text, not their translators.

**Recommendation: route B, on the technology-mapped netlist, using ASCII AIGER.**

- It is the only route here that removes logic synthesis from the trusted base.
- AIGER has one gate type, so the semantics a reader must accept are about 20 lines: `litB`, `runB`, `initB` and `word` in [Aig.lean](../../experiments/proved_exp_unit/Aig.lean).
- The port names and bit order are checked in Lean, not assumed.

What stays trusted:

1. The Lean kernel, including its big-number arithmetic.
2. Yosys reading its own mapped Verilog and the Liberty cell functions, `aigmap`, and `write_aiger`.
3. The Liberty file matching the real cells.
4. Lean's `include_str` reading the intended file.
5. Everything after synthesis: placement, routing, clocking, timing and fabrication. Re-importing the routed netlist would narrow this.

Routes A and C remain useful as cross-checks. The spike already includes a cheap version of C: an exhaustive Icarus simulation of the source RTL.

## 3. Proving the real-valued bound

| Error source | How it is proved | Status |
|---|---|---|
| Argument split | `Real.exp_add` | Done |
| Table entries | `chk` in [ExpTable.lean](../../experiments/proved_exp_unit/ExpTable.lean) keeps 64-bit integer lower and upper bounds on `exp(−i·s)`, rounding outward, and compares every entry. `table_sound` proves the check implies the real bound | Done, reusable for any step and precision |
| Starting constant `exp(−s)` | Mathlib `Real.exp_bound` with `norm_num` | Done for 1/16, 1/32 and 1/4096 |
| Product and final rounding | `mul_round` in [Exp16.lean](../../experiments/proved_exp_unit/Exp16.lean): `abs_add_le`, `mul_le_mul`, `Nat.lt_div_mul_add` | Done for these widths |
| Polynomial or interpolation error | Not needed here. Linear interpolation needs a second-derivative bound for `exp`; higher degree needs Taylor remainders | Missing |
| Reduction by `ln 2` | Not needed here. The conventional baseline needs an enclosure of `ln 2` | Missing |

The 16-bit bound (`f16_error`) uses the 512 table entries and algebra. It does not enumerate the 65,536 inputs.

**Compatibility.** The repo uses Lean 4.19.0 and Mathlib v4.19.0, and the spike uses that existing build.

- No general interval tactic was found in this Mathlib version.
- FloatLib (MIT) has `interval` and `roundoff` tactics and a correctly rounded `exp`, but it is pinned to Lean and Mathlib 4.37.0. It cannot be imported without another Mathlib build.
- RigorousErrorLNS (MIT) is pinned to 4.17.0-rc1. It bounds table-based logarithmic arithmetic, and its approach is relevant if interpolation is added.
- `bv_decide` in 4.19.0 adds the axiom `Lean.ofReduceBool`, which trusts the compiler. Confirmed with `#print axioms`. It also hit its default time limit on a 10-bit identity, `a * (b + 1) = a * b + a`.

## 4. Why prove it when it can be tested exhaustively?

For one 16-bit unit, the honest answer is that **the proof adds little**. Simulating all 65,536 inputs takes seconds, and an Arb or MPFR comparison gives the same fact. Even 24 or 32 bits can be tested exhaustively in software. The only gain is a smaller set of trusted tools.

A proof adds something in these cases:

| Case | Input space | Why testing fails |
|---|---|---|
| Softmax over 8 scores of 16 bits | 2^128 | The bound follows from the unit theorem and `softmax_error`. No test can cover it |
| Softmax over any `n` | Unbounded | One theorem covers all sizes |
| A 19 × 19 multiplier for all operands | 2^38 | Slow in software and impractical at gate level. Needed when the multiplier is reused |
| Three-table unit with 40 or more input bits | 2^40 and up | Exhaustive comparison is impractical |
| Any change of width or table size | Many designs | The table lemma is parametric; each new design needs only its tables rechecked |

So the 16-bit unit should be judged as a *component with a usable theorem*. If the softmax milestone is dropped, use exhaustive testing instead and stop.

## 5. Reuse from this repo

| Path | Use |
|---|---|
| [lean/lakefile.toml](../../lean/lakefile.toml), `lean/.lake/packages/mathlib` | Existing build, used read-only |
| [TRUST_BOUNDARY.md](../../TRUST_BOUNDARY.md) | Evidence grades and the allowed axiom list |
| [hardware/qwen_fixed/qf_pe.v](../../hardware/qwen_fixed/qf_pe.v) and `exp.hex` | Best starting point for the conventional baseline: 512-segment `2^x` with linear interpolation |
| [hardware/qwen_hbm/exp36.hex](../../hardware/qwen_hbm/exp36.hex), [pack_exp.py](../../hardware/qwen_hbm/pack_exp.py) | Compressed form of the same table |
| [hardware/qwen_hbm/prove_align.sh](../../hardware/qwen_hbm/prove_align.sh) | Pattern for a Yosys SAT miter (route C cross-check) |
| [experiments/r2_4bit_sdf_shootout/run_shootout.sh](../../experiments/r2_4bit_sdf_shootout/run_shootout.sh) | Place-and-route plus delay-annotated energy flow, offline container |
| [EML-based Products/eml-certify/fp_certification.py](../../EML-based%20Products/eml-certify/fp_certification.py) | Independent Arb check of the proved bound |
| [lean/EML/MonotoneIntervals.lean](../../lean/EML/MonotoneIntervals.lean) | Monotone real intervals. Ideas only; it has no rounding |

**What cannot be reused**

- The rest of `lean/EML`. It covers exact identities and complex branch cuts, not rounding.
- Existing `exp` accuracy figures. The `qwen_fixed` README describes them as sampled observations, "not worst-case guarantees".
- Arb certificates as proofs. They trust FLINT and Python.

**Was there already a Lean rounding theorem for a circuit?** No. I searched every tracked `.lean` file for `BitVec`, rounding, `ulp`, Verilog, netlist, `bv_decide`, `native_decide` and `Real.exp` inequalities. The hits are strict bounds on constants, monotonicity lemmas and one `native_decide` test fixture. None mentions a circuit or a rounding error.

## 6. Literature check

### Work that narrows the gap

| Work | What it has | What it lacks for this claim |
|---|---|---|
| Abdel-Hamid, Tahar, Harrison, *Hierarchical Verification of ... Exponential Function using HOL* ([PDF](https://www.inf.ed.ac.uk/publications/online/0046/b001.pdf)) | Gate-level and RTL IEEE `exp` proved in HOL against a behavioural specification, building on Harrison's 1997 error proof | HOL, not Lean. The netlist was modelled in HOL. Its conclusion lists the link to Harrison's real-valued result as future work |
| Akbarpour, Abdel-Hamid, Tahar, Harrison, *Computer Journal* 53, 2010 ([DOI](https://doi.org/10.1093/comjnl/bxp023)) | Follow-up on a synthesized `exp`. **It may well complete that link** | Full text not obtained. Must be read before any claim |
| Nguyen et al., *Rigorous Error Analysis for Logarithmic Number Systems* ([PDF](https://par.nsf.gov/servlets/purl/10582087)) | Lean 4 real-valued error bounds for table-based hardware arithmetic | No link to RTL found. The functions are LNS add and subtract |
| Coward et al., 2022 ([DOI](https://doi.org/10.1145/3543670)) | Transcendental hardware checked with MetiTarski, including commercial designs | Not a small-kernel proof |
| Saltworks ([repo](https://github.com/jyh/saltworks), arXiv 2608.21356) | Lean netlist importer and **the same truth-table-as-number method**, months before this spike | No `exp` or real-valued bound found |
| Axilicon (arXiv 2612.18767, 11 Dec 2026) | Lean proofs from RTL to routed sky130 netlists | No real-valued bound found. SAT steps trust the Lean compiler |
| Sparkle ([repo](https://github.com/Verilean/sparkle)) | Lean HDL, real-valued certificates for fixed-point *control* loops, and a softmax circuit with an `exp` table | Its softmax proof file holds only `native_decide` facts such as `exp(0) = 1` and width checks. The table comes from `Float.exp` |
| Faissole et al., ITP 2024 | End-to-end verified `exp` in Coq | Software floating point |
| FloatLib (arXiv 2609.19352) | Lean `exp` with correct rounding | No RTL link seen |
| Orloski et al. (arXiv 2205.09504) | Interpolator RTL checked with HECTOR | Bounds generated in Python; commercial checker |

### Conclusion

**Not found in this search: a Lean-checked real-valued error bound for `exp` tied to RTL or a netlist.** The same goal in HOL is at least mostly achieved, and probably fully. The defensible description is "first found in Lean, with synthesis outside the trusted base". The evaluation method is not new either.

### Searches run

- Web: Lean exp RTL error bound; verified softmax RTL; proof-assistant elementary-function hardware; ACL2 transcendental RTL; Lean Yosys or AIGER import; Lean activation lookup tables; verified softmax in Coq, Isabelle or HOL4; the HOL exp papers by title.
- arXiv API: six queries combining Lean, softmax, exponential, RTL, hardware, theorem prover and fixed-point.
- GitHub: code search for Lean files with `Real.exp` near hardware terms, and for `yosys` in Lean files. One query was rate-limited. Five repository searches returned nothing.
- Source read directly: Sparkle's softmax and fixed-point proof files, Saltworks' `BitSliced.lean`.

Not searched: IEEE Xplore, ACM full text, the ACL2 community books, theses, and private or commercial work.

## 7. What the spike showed

Everything runs from one script. It writes only to the build directory it is given.

```bash
experiments/proved_exp_unit/run.sh /path/outside/repo        # 8-bit proof, 16-bit bound, controls
experiments/proved_exp_unit/run.sh /path/outside/repo full   # also the 16-bit netlist link
```

The final full run took 365 s on a busy 16-thread machine and exited 0. It uses Yosys 0.69, Icarus 13.0 and the IHP SG13G2 Liberty file already on this machine. That Liberty file is under `/tmp` and may disappear; set `LIB` to point elsewhere.

| Step | Result |
|---|---|
| Truth-table evaluator proved equal to the reference semantics | Pass |
| 8-bit netlist (278 AND gates) equals the integer function | Pass, kernel-checked |
| 8-bit bound: within `2^-9`, half an output step | Pass, kernel-checked |
| 16-bit integer function within `(49/64) · 2^-16` | Pass, kernel-checked |
| 16-bit netlist (4,864 AND gates) equals the integer function | Pass, kernel-checked, 185 to 220 s and about 7.3 GB |
| Softmax composition for any `n` | Pass, kernel-checked, ideal division |
| Kernel proves the check *false* for an inverted gate input, swapped input ports, and a wrong table entry | Pass, 3 of 3, with a passing control |
| All 556 single-inversion mutants of the 8-bit netlist | All rejected, agreeing with a separate Python evaluator. This sweep uses compiled Lean and is a test, not a proof |
| RTL simulation against 40-digit decimal arithmetic, all inputs | Worst error 0.495 steps (8-bit) and 0.696 steps (16-bit), inside the proved 0.5 and 0.766 |

**What went wrong on the way**

- The first 16-bit link attempt hit a 550 s limit. The parser and lookups were slow to reduce in the kernel. They were rewritten with raw recursors in [Fast.lean](../../experiments/proved_exp_unit/Fast.lean), which is proved equal to the readable version.
- The second attempt failed with `maximum number of heartbeats (200000) has been reached`, leaving `sorryAx` in the axiom list. Moving the check into its own theorem with the heartbeat limit off fixed it. That limit is a time budget and does not affect soundness.
- Yosys prints "Treating undriven bit ... like $anyseq" for the input ports during AIGER export. The file still has exactly the expected inputs, and Lean checks the count and names. The cause was not investigated.

Pre-layout size, typical corner, no wires, no timing constraint. These are not a comparison with anything:

| Unit | Cells | Area (µm²) | Longest path (ns) |
|---|---:|---:|---:|
| 8-bit table | 157 | 1,486 | 0.73 |
| 16-bit, two tables and a multiplier | 2,594 | 26,179 | 4.88 |

## 8. Milestones

Pass marks and stop rules are fixed now. Changing one requires a dated note here before the run.

### M1. Link a circuit too wide for truth tables (go or stop)

Prove that the mapped netlist of the 19 × 19 multiplier, with 38 input bits, computes `a * b` for **all** operands. Then use it to link a 24-bit, three-table unit.

A flat truth table fails at 24 inputs: one wire takes 2 MiB, so roughly 10,000 wires would take about 20 GiB. The proof has to follow the circuit's structure instead: check small blocks by truth table, then compose them by induction.

- **Pass:** all of the following.
  - A kernel-checked theorem using only the three standard axioms.
  - The three planted faults, repeated on this netlist, are proved to fail.
  - The full check stays within 2 hours and 24 GB on this machine.
- **Attempts allowed:** three.
  1. Keep the adder-row hierarchy through synthesis and compose the rows.
  2. Synthesize flat and prove at named cut points.
  3. Use a SAT certificate checked by the kernel rather than compiled code.
- **Stop the project** if all three fail, or if the only success needs `native_decide`, `Lean.ofReduceBool` or a hand-written netlist model. Keep the small-unit result as a note and use exhaustive testing for products.

### M2. Freeze the 16-bit unit and read the 2010 paper

- Add saturation for `d ≥ 16` and an output register. Import the netlist again after placement and routing.
- **Pass:** the section 1 theorem holds for the routed netlist, and an Arb check over all 65,536 inputs agrees.
- **Stop** if the routed netlist cannot be imported without adding trusted steps beyond section 2.
- Read the *Computer Journal* paper in full. If it proves a real-valued bound from gates, say so wherever this work is described.

### M3. Compare with a conventional unit at equal guaranteed accuracy

See section 9.

- **Pass:** the proved unit's energy per result *and* its area are each at most 1.25 times the conventional unit's, at the same clock.
- **Stop using this architecture** if either exceeds 1.25. Attempt the conventional datapath's proof once. If that fails, end the hardware part and report the proof method only.

### M4. Softmax with n = 8

- Subtract from the maximum, eight exp results, sum, and a divider with its own rounding theorem.
- **Pass:** one theorem from the netlist to the true softmax, each output within `2^-12`, covering 128 bits of input. The exp share is `9 · (49/64) · 2^-16 ≈ 1.05e-4`, leaving about `1.39e-4` for the divider.
- **Stop** if the composed bound exceeds `2^-12`, or if sequential control cannot be linked under the M1 rules.

## 9. Comparison with a conventional exp unit

**Baseline.** Multiply by `log2(e)`, split into integer and fraction, look up `2^f` in a segmented table with linear interpolation, then shift. Start from `qf_pe.v`, cut to the same formats. A FloPoCo-generated unit is a useful second baseline, but it is not installed and its licence must be checked first.

**Equal guaranteed accuracy.** Both units take U4.12 and return U1.16.

- Each must have worst-case error at most `(49/64) · 2^-16`.
- The baseline's bound comes from an exhaustive Arb check of all 65,536 inputs. It does not need a Lean proof to be a fair opponent.
- Choose the *smallest* baseline table and guard bits that meet the bound. An oversized baseline would flatter our unit.

**Measurement**, using the installed LibreLane 3.0.17 container with networking off, and the pattern in `run_shootout.sh`:

1. Same library, corner, clock, register placement, utilisation and synthesis settings.
2. Area after routing, with zero design-rule violations.
3. Delay from OpenSTA with extracted wires. Sweep the clock for each unit.
4. Energy from delay-annotated gate simulation, so glitches count. Use the same input stream for both: uniform inputs, plus score differences from a saved model trace.
5. Report at least three placement seeds and their spread.

The proof itself costs no silicon. The question is whether the architecture that is *easy to prove* is larger than the usual one.

## 10. Risks

| Risk | Effect | Response |
|---|---|---|
| Multiplier netlists resist structural proof | No wide unit | M1 tests it first |
| Preserving hierarchy for the proof makes the circuit larger | Loses M3 | Measure it in M3 against flat synthesis |
| The Yosys AIGER writer or Liberty reader is wrong | The theorem describes a different circuit | Compare with simulation. Add a second, independent netlist reader |
| Two full multiplier-sized tables cost more than interpolation | Loses M3 | Stop rule in M3 |
| Absolute error grows with `n` | Weak bound for long rows | Decide on a relative-error format before M4 |
| Lean upgrade breaks kernel speed or lemma names | Rework | Keep 4.19.0 pinned for this folder |

## 11. Open questions and what remains unverified

- Does the 2010 HOL paper prove the full chain from gates to a real-valued bound?
- Which output format should the final softmax use: absolute or relative error?
- Is `2^-12` per softmax output good enough for any real model? No model was tested.
- Can the netlist checks extend to registers and control? The spike is combinational only.
- No conventional unit was built, so there is no area, delay or energy comparison yet.
- No placement, routing or power analysis was run on these units.
- LeanHardware, Axilicon, TheoremV and Rtl2lean were not run. Their descriptions come from papers and READMEs.
- The tool index and `START_HERE.md` were not updated, because this task allowed new files only.
- Only the kernel in the Lean 4.19.0 binary checked these proofs. No second, independent checker was used.
