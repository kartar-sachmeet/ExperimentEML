# CertiMath-HW: Automated Discovery, Standard-Cell Hardware Generation, and Zero-Axiom Formal Numerical Verification

**Date:** 2026-12-27  
**Budget spent:** `$0` (100% local open-source toolchain: Yosys 0.69 + ABC, Icarus Verilog 13.0, IHP SG13G2 130 nm standard cells, Lean 4.19.0 + Mathlib)  
- **Machine-readable ledger:** [VERIFIED_MATH_HW.json](VERIFIED_MATH_HW.json)
- **Follow-up Kill-Test KT-1 (OpenROAD Global-Route PPA + CSA/Pruning Audit):** [VERIFIED_MATH_HW_KT1.md](VERIFIED_MATH_HW_KT1.md) ([JSON](VERIFIED_MATH_HW_KT1.json)) — **Formal Gate PASS (`3/3` zero-extra-axiom, `9/9` negative controls), Commercial PPA Gate FAIL (`2/3` global-route area loss at 16-bit; clears all 4 criteria on the single 24-bit benchmark `exp24_csa`).**
- **Code & Tests:** [experiments/verified_math_hw/](../../experiments/verified_math_hw/), [tests/test_verified_math_hw.py](../../tests/test_verified_math_hw.py)

---

## 1. Executive Answer

> **Question:** *Can we build a system that takes a mathematical computation, discovers efficient equivalent representations, generates hardware for them, and formally verifies their numerical error?*

**Answer: Yes — technically proven on real 130 nm standard cells and Lean 4.19.0 with zero extra axioms — AND our shootout uncovered two decisive engineering realities that bound where this wins as a product:**

1. **Wall 1 (Verification Beyond Truth Tables) is CRACKED.** Our compositional flat-AIGER cone-cut verifier ([AigCore.lean](file:///home/sachmeet/Documents/Kartar/Kartar2/ExperimentEML/experiments/verified_math_hw/lean/AigCore.lean)) parses a single flat, technology-mapped ASCII AIGER (`.aag`) netlist directly inside Lean 4's kernel (no synthesis tool, Python script, netlist translator, `native_decide`, or `Lean.ofReduceBool` in the trusted computing base) and proves end-to-end theorems up to **`2^24 = 16,777,216` inputs (`exp24` → `Real.exp`)** and **`2^38 = 274,877,906,944` operand pairs (`mul19`)**, strictly under Lean's 3 standard axioms `[propext, Classical.choice, Quot.sound]`. Every proved circuit also passes **3 planted gate-level fault negative controls** proved `false` in Lean's kernel.
2. **Wall 2 (Why Automated Multi-Representation Discovery Matters — Finding M3).** On `exp(-x)` (`U4.12 → U1.16`, guaranteed error `≤ 49/64 = 0.765625 ULP`) mapped to real IHP SG13G2 130 nm cells, **conventional range reduction + 128-segment PWL + barrel shifter (`R3_RangeRed_LinInterp_Conv`, `21,474 µm²`) beat the split-table multiplicative identity (`R1_Split2_Flat`, `26,179 µm²`) by `-18.0%` area** and beat `R2_Split2_Struct` (`31,415 µm²`) by `-31.6%`. On `sigmoid(x)` (`U3.13 → U0.16`, `≤ 2.0 ULP`), segmented PWL (`S1_PWL_Flat`, `12,367 µm²`) beat zero-multiplier multipartite (`S3`, `21,893 µm²`) by **`-43.5%`**. Hardcoding a single algebraic identity loses on silicon — multi-representation search against real standard-cell PPA is genuinely necessary.
3. **Honest Structural-Verification Area Tax.** Preserving `(* keep_hierarchy *)` cut-point boundaries for cone-cut verification adds **`+15.1%` area on `mul19`** (`23,975` vs `20,837 µm²`), **`+18.0%` on `sigmoid16`** (`14,598` vs `12,367 µm²`), and **`+20.0%` on `exp16`** (`31,415` vs `26,179 µm²`) when comparing identical math. However, on **`exp24`**, explicitly pruning dead low partial-product limbs (`i + j ≤ 2`) inside the structured multiplier *reversed* the tax: **`exp24_struct` (`44,884 µm²`) is `-8.7%` smaller than naive flat RTL (`49,158 µm²`)** while still proving `≤ 2.0 ULP` over all `16.8M` inputs.

---

## 2. Wall 1 Results: Zero-Axiom Silicon-to-Reals Proofs Beyond Truth Tables

All three circuits were synthesized with Yosys 0.69 + ABC to IHP SG13G2 130 nm standard cells, flattened to a single ASCII AIGER (`.aag`) file, and verified directly from that `.aag` string inside Lean 4.19.0's kernel. No external SAT solver, no Yosys equivalence check, no Python code, and no `native_decide` / `Lean.ofReduceBool` is trusted.

| Circuit & Theorem | Input Space | Scale vs `2^16` | Proved Spec (Exact Reals / Nat) | Empirical Max Err | IHP SG13G2 Struct (Flat) Area | Area Ratio | Cones (`max k`) | Lean Proof Time | 3-Fault Reject Time | Axioms (`#print axioms`) |
|---|---:|---:|---|---:|---:|---:|---:|---:|---:|---|
| **`mul19`** ([prove_m1.py](file:///home/sachmeet/Documents/Kartar/Kartar2/ExperimentEML/experiments/verified_math_hw/prove_m1.py)) | `2^38` (`274.9B`) | **4,194,304×** | `circuit aagMul19 (a + b·2^19) = a * b` | `0` (exact) | `23,975 µm²` / `2,320` cells (`20,837 µm²` / `2,036` cells) | `1.151×` (`+15.1%`) | `63` (`k ≤ 10`) | `272.3 s` | `77.2 s` | `[propext, Classical.choice, Quot.sound]` |
| **`exp24`** ([prove_exp24.py](file:///home/sachmeet/Documents/Kartar/Kartar2/ExperimentEML/experiments/verified_math_hw/prove_exp24.py)) | `2^24` (`16.8M`) | **256×** | `\|circuit/2^24 - Real.exp(-x/2^20)\| ≤ 2^-23` (`2.0 ULP`) | `1.193 ULP` (`4,096+` vecs) | `44,884 µm²` / `4,506` cells (`49,158 µm²` / `4,860` cells) | `0.913×` (`-8.7%`*) | `101` (`k ≤ 10`) | `513.5 s` | `169.0 s` | `[propext, Classical.choice, Quot.sound]` |
| **`sigmoid16`** ([prove_sigmoid16.py](file:///home/sachmeet/Documents/Kartar/Kartar2/ExperimentEML/experiments/verified_math_hw/prove_sigmoid16.py)) | `2^16` (`65,536`) | `1×` (2nd fn) | `\|circuit/2^16 - 1/(1+Real.exp(-x/2^13))\| ≤ 2^-15` (`2.0 ULP`) | `1.086 ULP` (all `65,536`) | `14,598 µm²` / `1,505` cells (`12,367 µm²` / `1,282` cells) | `1.180×` (`+18.0%`) | `22` (`k ≤ 10`) | `168.7 s` | `59.5 s` | `[propext, Classical.choice, Quot.sound]` |

*\*Disclosure on `exp24` `-8.7%` area:* `exp24_flat` synthesizes the naive behavioral full `24×21` product and slices `[44:20]`, whereas `exp24_struct` explicitly omits the low partial-product limbs `i + j ≤ 2` (and `q0·c0` low bits) whose contribution is formally bounded in `Exp24Proof.lean`. When comparing identical un-pruned math (`mul19`, `sigmoid16`, `exp16`), keeping cut-point hierarchies costs `+15%` to `+20%` cell area.

### Trust Boundary & Negative Controls
- **Trusted Computing Base (TCB):** Only Lean 4.19.0's kernel + Mathlib's `Real.exp` + the ~20-line AIGER semantics (`litB`, `runB`, `initB`, `word`, `Aig.eval`, `circuit`) in [AigCore.lean](file:///home/sachmeet/Documents/Kartar/Kartar2/ExperimentEML/experiments/verified_math_hw/lean/AigCore.lean).
- **Cut-wire matching (untrusted hint):** [aig_cert.py](file:///home/sachmeet/Documents/Kartar/Kartar2/ExperimentEML/experiments/verified_math_hw/aig_cert.py) uses exact syntactic AIG Merkle hashing (`merkle_hash_aag` / `merkle_hash_yosys_aig_json`) to identify cut literals between Yosys's JSON and the flat `.aag`. Even if Python's matcher were malicious or buggy, Lean's `checkCircuitCones` checks every cone directly on the flat `.aag` and rejects any mismatch.
- **Planted Fault Negative Controls (9/9 rejected in Lean's kernel):** For each of `mul19`, `sigmoid16`, and `exp24`, we mutate the real `.aag` netlist in 3 ways — (1) inverting one internal gate input inside a cone, (2) swapping `i0`/`i1` input port symbols, and (3) inverting one output bit — and prove `checkCircuitCones ... = false` via `decide +kernel` (axioms strictly `[propext]`).

---

## 3. Wall 2 Results: Automated Multi-Representation Discovery & IHP SG13G2 Shootout

[discover.py](file:///home/sachmeet/Documents/Kartar/Kartar2/ExperimentEML/experiments/verified_math_hw/discover.py) searches parameterized representations, emits synthesizable Verilog, verifies **100% of all `65,536` inputs** on Icarus Verilog against 80-digit `Decimal` reference arithmetic, and maps every candidate onto IHP SG13G2 130 nm standard cells.

### Target 1: `exp(-x)` (`U4.12 → U1.16`, spec `≤ 49/64 = 0.765625 ULP`)

| Rep ID | Mathematical Representation | Max Err (ULP) | Meets Spec? | `iverilog` 65,536/65,536 | IHP SG13G2 Cells | IHP SG13G2 Area (µm²) | AIG ANDs | Area vs `R1` |
|---|---|---:|:---:|:---:|---:|---:|---:|---:|
| **`R3_RangeRed_LinInterp_Conv`** | **`2^(-k)·2^(-f)` (`log2(e)` const-mul + 128-seg PWL + barrel shift)** | **`0.7484`** | **PASS** | **EXACT** | **`2,095`** | **`21,474.48`** | **`3,449`** | **`-18.0%` (WINNER)** |
| `R1_Split2_Flat` | `exp(-hi) · exp(-lo)` (2×256 ROMs + flat 19×19 mult) | `0.6961` | PASS | EXACT | `2,594` | `26,178.81` | `4,226` | `0.0%` (baseline) |
| `R2_Split2_Struct` | `exp(-hi) · exp(-lo)` (2×256 ROMs + cone-verifiable limb mult) | `0.6961` | PASS | EXACT | `3,122` | `31,414.67` | `4,924` | `+20.0%` |
| `R4_Direct_Taylor2` | `1×256 ROM · (1 - lo + lo²/2)` (cubic term `lo³/6` too large) | `2.8370` | FAIL | EXACT | `2,409` | `23,994.99` | `3,878` | `-8.3%` (invalid) |
| `R5_Multipartite_AddOnly` | Zero multipliers: `(9, 4, 3, 0)` multipartite (12,288 ROM entries) | `1.2631` | FAIL | EXACT | `5,261` | `48,960.07` | `9,172` | `+87.0%` (invalid) |

### Target 2: `sigmoid(x) = 1 / (1 + exp(-x))` (`U3.13 → U0.16`, spec `≤ 2^-15 = 2.0 ULP`)

| Rep ID | Mathematical Representation | Max Err (ULP) | Meets Spec? | `iverilog` 65,536/65,536 | IHP SG13G2 Cells | IHP SG13G2 Area (µm²) | AIG ANDs | Area vs `S1` |
|---|---|---:|:---:|:---:|---:|---:|---:|---:|
| **`S1_PWL_Flat`** | **256-seg midpoint-shifted PWL + flat 12×8 mult** | **`1.0860`** | **PASS** | **EXACT** | **`1,282`** | **`12,367.37`** | **`2,099`** | **`0.0%` (WINNER)** |
| **`S2_PWL_Struct`** | **256-seg PWL + cone-verifiable 6×4 limb mult (FORMALLY PROVED)** | **`1.0860`** | **PASS** | **EXACT** | **`1,505`** | **`14,598.21`** | **`2,387`** | **`+18.0%`** |
| `S3_Multipartite_AddOnly` | Zero multipliers: `(6, 4, 3, 3)` tripartite (2,048 entries) | `1.9179` | PASS | EXACT | `2,363` | `21,892.78` | `4,053` | `+77.0%` |

**Key Takeaway (M3):** At 16 bits, zero-multiplier multipartite tables blow up in combinational ROM area (`+77%` to `+87%`), while classic range reduction + PWL (`R3`) beats multiplicative splitting (`R1`) by `-18.0%`. Any real tool MUST search across representation families against actual standard-cell synthesis, not commit to one math trick.

---

## 4. Honest Positioning Against Prior Art

We did **not** invent hardware arithmetic generation, e-graph RTL rewriting, or Lean 4 hardware verification. Here is exactly where this prototype sits relative to established work:

| Prior Art | What It Does Well | What It Does NOT Do (or Where We Differ) |
|---|---|---|
| **ROVER** (Coward, Drane, Constantinides — Imperial / Intel) | Equality saturation (e-graphs) + ILP extraction for RTL datapath optimization (up to 63% area reduction) with formal equivalence certificates. | Operates on RTL algebraic equivalences (typically exact bit-level or fixed-error rewrites verified via commercial/SMT equivalence); does not produce zero-axiom Lean kernel proofs from a flat standard-cell AIGER netlist to Mathlib `Real.exp`. |
| **FloPoCo** (de Dinechin et al.) | Industry-standard open-source generator of pipelined arithmetic & elementary-function cores (multipartite, polynomials, range reduction, faithful rounding). | Generates RTL with paper-and-pencil / testbench error guarantees; does not emit machine-checked formal proofs linking the mapped gate netlist to real numbers. |
| **Herbie** (Panchekha et al.) | Automated rewriting of floating-point expressions to minimize numerical error. | Software floating-point expressions only; no RTL generation, no standard-cell PPA, no formal gate-level verification. |
| **Akbarpour, Abdel-Hamid, Tahar & Harrison** (*The Computer Journal*, 2010) | Verified a synthesized IEEE-754 floating-point exponential unit in HOL. | Hand-crafted proof for one specific design; not an automated multi-representation search + proof-emitting pipeline. |
| **Salt** (Hickey, `arXiv:2608.21356`) | End-to-end AI-directed verified RISC-V stack in Lean 4 down to taped-out silicon, using Lean 4 + SAT equivalence at the silicon boundary. | Focuses on processor/ISA correctness and uses SAT checking at the silicon boundary rather than real-analysis transcendental error bounds checked purely inside Lean's kernel. |
| **FloatLib** (George, Adkisson, Anandkumar, `arXiv:2609.19352`) | Unified Lean 4 library for IEEE-754, posit, P3109, and ML floating-point arithmetic. | Mathematical/format-level semantics and rounding automation; does not verify flat synthesized gate-level netlists. |
| **Axilicon** (Kayarabettu, `arXiv:2612.18767`) & **Sparkle** (Verilean) | Lean 4 hardware verification frameworks (translating Yosys netlists to Lean, or embedded Lean HDL emitting SystemVerilog). | Rely on a trusted translator compiler (`Lean Chip Engine`) or HDL code generator (see trust-boundary audit below). |
| **Mahmud** (`arXiv:2612.19369`, *"How Much Can You Trust a Lean 4 Hardware Proof?"*) | Surveys 32 Lean 4 hardware works and audits 12 projects, formalizing trust profiles (flagging trusted translators, `native_decide`, and `Lean.ofReduceBool`). | Our prototype uses flat `.aag` parsed inside Lean, `decide +kernel` only, zero `Lean.ofReduceBool`, zero trusted Python matching hints for the `.aag`-to-reals theorem, and 3/3 negative controls rejected per circuit (self-assessed; not independently certified under Mahmud's framework). |

**Honest Novelty Assessment:** Combining (a) multi-representation search ranked by real standard-cell synthesis, (b) automated structural cone emission + exact Merkle cut extraction, and (c) zero-axiom Lean 4 kernel proofs from a flat mapped `.aag` netlist directly to Mathlib `Real` transcendental bounds beyond `2^16` (`2^24` `exp24`, `2^38` `mul19`) is a **genuinely differentiated research prototype** — not a generic wrapper, and not yet a finished commercial EDA tool.

---

## 5. Honest Limitations & What Is NOT Solved Yet

1. **Combinational only (no pipelining / sequential retiming yet).** Real high-frequency math IP (`>1 GHz`) needs pipeline registers and retiming; our cone-cut verifier currently targets combinational `.aag` (`L = 0` latches). Extending to pipelined combinational stages requires cycle-aligned cut boundaries across registers.
2. **Pre-P&R area only (no post-route timing or switching power).** Yosys+ABC gives real IHP SG13G2 cell counts and cell area, not post-OpenROAD clock-tree, routing congestion, glitch power, or static timing signoff (`delay_ns` was not extracted from ABC's log in this run).
3. **Proof templates are semi-automated per architecture family.** Cone extraction, Merkle matching, cone specs, and Lean file generation are 100% automated in Python, and the `AigCore.lean` kernel is 100% reusable — but each new representation family (`PWL`, `Split2`, `RangeRed`, `Exp24`) still needed a tailored algebraic-assembly generator and real-analysis proof template. Generalizing to arbitrary compiler-discovered DAGs (e.g., automatically proving `R3_RangeRed_LinInterp_Conv`) is the next real research problem.
4. **Structural hierarchy tax (`+15%` to `+20%`) when not paired with limb pruning.** Without cross-boundary ABC optimization, keeping `k ≤ 10` cone boundaries costs ~15–20% area unless the formal error budget is used to prune redundant hardware (as in `exp24`'s `-8.7%` win).
5. **Commercial willingness-to-pay risk.** In industry, teams already combine **FloPoCo** or internal generators + **JasperGold / VC Formal / Formality** (which verify flat multipliers and datapaths without a `+15%` area tax, albeit trusting a commercial solver rather than a Lean kernel). Customers who specifically pay for *kernel-checked real-analysis proofs on mapped netlists* are a narrow niche (aerospace/avionics DO-254, safety-critical robotics/automotive ISO 26262 ASIL-D, cryptographic/ZK arithmetic, or high-assurance defense silicon) unless the tool beats commercial PPA *while* giving the proof for free.

---

## 6. Clear Go / Stop Verdict

- **Research / Publication Verdict: STRONG GO.** You have a clean, reproducible, zero-axiom artifact (`mul19` `2^38`, `exp24` `2^24`, `sigmoid16` `2^16`, 9/9 planted faults rejected, 8-candidate real 130 nm shootout) that directly addresses the exact trust-boundary gap highlighted in Mahmud (`arXiv:2612.19369`) while beating truth-table limits by `256×` to `4.2M×`.
- **Standalone Venture / Product Verdict: CONDITIONAL HOLD (Kill-Test Required Before Building a Company Around It).** Do **not** build a startup on "+15% area tax for a Lean certificate on combinational 16b/24b math blocks." Only push toward a product if you first pass TWO `$0` kill-tests:
  1. **KT-1 (COMPLETED & AUDITED — Formal PASS, Commercial PPA FAIL; see [VERIFIED_MATH_HW_KT1.md](VERIFIED_MATH_HW_KT1.md)):** Proved `exp24_csa`, `exp16_r3`, and `rsqrt16` with zero extra axioms (`9/9` negative controls rejected), but OpenROAD global-route estimates showed `pruned_struct` loses on area on `2/3` benchmarks (`exp16_r3` `+22.0%`, `rsqrt16` `+7.7%`) while clearing all 4 area/delay/hierarchy-tax criteria on the single 24-bit benchmark `exp24_csa` (`-4.7%` area, `-6.7%` delay, `1.099×` area / `0.981×` delay vs same-topology `pruned_flat_csa`). Among functionally verified flat arms, `exp24_csa_flat` (`-13.3%`/`-4.9%`), `exp16_r3_pruned_flat` (`-7.8%`/`-5.6%`), and `rsqrt16_pruned_flat` (`-7.5%`/`-4.8%`) beat their unpruned references on both area and delay.
  2. **KT-2 (Customer pull beyond academic elegance):** Validate with 5 real silicon/formal-verification leads (aerospace, automotive ASIL-D, AI-accelerator math IP teams) whether they will pay for automated verified math-IP generation when they already license JasperGold/Formality — and whether their actual pain point is **error-bounded approximation discovery (PPA)** rather than Lean kernel axioms.
