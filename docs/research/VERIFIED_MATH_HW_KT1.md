# CertiMath-HW Kill-Test KT-1: Pre-Registration, Post-OpenROAD PPA Audit, and CSA/Pruning Verification

- **Date:** 2026-12-27
- **Status:** COMPLETED & INDEPENDENTLY AUDITED (Codex `t14h`, `/dev/shm/codex_kt1_audit.md`) — **Mandatory Formal Gate: PASS** (`3/3` zero-extra-axiom Lean 4.19.0 kernel proofs, `9/9` negative controls rejected, `15/15` tests passing / `0` skipped); **Commercial PPA Gate: FAIL** per locked Section 1.3 (`pruned_struct` loses on OpenROAD global-route area on `2/3` benchmarks at 16-bit while meeting all 4 area/delay/hierarchy-tax criteria on the single 24-bit benchmark `exp24_csa`).
- **Machine-readable ledger:** [VERIFIED_MATH_HW_KT1.json](VERIFIED_MATH_HW_KT1.json)
- **Budget spent:** `$0` (100% local open-source toolchain: Yosys 0.69 + ABC, OpenSTA 2.7.0, OpenROAD 2026-02-17, Icarus Verilog 13.0, IHP SG13G2 130 nm PDK, Lean 4.19.0 + Mathlib)
- **Prior baseline report:** [VERIFIED_MATH_HW.md](VERIFIED_MATH_HW.md)

---

## 1. Locked Pre-Registration (Written Before Running KT-1)

### 1.1 Why This Kill-Test Exists (Audit of Phase 1 Weaknesses)
Our Phase 1 report ([VERIFIED_MATH_HW.md](file:///home/sachmeet/Documents/Kartar/Kartar2/ExperimentEML/docs/research/VERIFIED_MATH_HW.md)) proved `mul19` (`2^38`), `exp24` (`2^24`), and `sigmoid16` (`2^16`) with zero extra axioms, and hinted that `exp24_struct` (`44,884 µm²`) beat naive flat RTL (`49,158 µm²`) by `-8.7%`. Auditing Phase 1 with OpenSTA exposed **three critical gaps** that must be tested honestly before claiming any commercial PPA wedge:

1. **Timing tax was hidden:** Pre-P&R OpenSTA on Phase 1's existing netlists immediately revealed that `exp24_struct` (using ripple-carry 4-bit adder cones) has critical-path delay **`15.20 ns`** vs `exp24_flat`'s **`11.91 ns`** (**`+27.6%` slower**), and `exp16_r3_flat` (`R3_RangeRed_LinInterp_Conv`, our `-18.0%` area winner) has delay **`13.10 ns`** vs `exp16_r1_flat`'s **`4.88 ns`** (`2.68×` slower).
2. **Missing fair control (`pruned_flat`):** Comparing `exp24_struct` (limb-pruned) only against `exp24_flat` (unpruned full `24×21` product) conflated (a) error-budget pruning gains with (b) the structural-hierarchy tax. Every KT-1 benchmark MUST include **`pruned_flat`** (the exact same pruned math flattened by ABC) to measure pure hierarchy tax `pruned_struct / pruned_flat` directly.
3. **Unproved winning architecture & narrow function coverage:** `R3_RangeRed_LinInterp_Conv` (the Phase 1 `exp16` area winner) had never been formally proved with cone-cuts (it requires constant-multiplier + PWL + barrel shifter), and we had no non-exponential AI/RMSNorm transcendental (`rsqrt16`: `1 / √x`).

### 1.2 Locked 3-Benchmark × 3-Arm Experimental Protocol
Every arm is synthesized with the identical Yosys 0.69 + ABC IHP SG13G2 130 nm flow (`aig_cert.synthesize_to_flat_aig`) and evaluated with the identical OpenSTA + OpenROAD physical flow (`sta_pnr.evaluate_netlist_ppa`: `sg13g2_buf_4` input drivers, `0.05 pF` output load, `CoreSite`, 50% utilization, Metal2–Metal5 global routing, `repair_design`, `estimate_parasitics -global_routing`).

1. **Benchmark 1 — `exp24` (`exp(-x)`, `U4.20 → U1.24`, `2^24 = 16.8M` inputs, spec `≤ 2^-23 = 2.0 ULP`):**
   - `unpruned_flat`: Phase 1 naive behavioral full `24×21` + `15×8` RTL (`exp24_flat`).
   - `pruned_struct_ripple`: Phase 1 `exp24_struct` (limb-pruned, sequential 4-bit ripple adders).
   - `pruned_struct_csa`: **NEW** limb-pruned + **3-bit Carry-Save Adder (`csa_3`, `k = 9`) reduction tree** + **carry-select/fast final adder** (`k ≤ 10`), formally proved end-to-end in Lean 4.19.0 against `Real.exp`.
   - `pruned_flat`: exact same limb-pruned arithmetic flattened by ABC (`flatten_synth=True`).
2. **Benchmark 2 — `exp16_r3` (`exp(-x)`, `U4.12 → U1.16`, `2^16` inputs, spec `≤ 49/64 = 0.765625 ULP`):**
   - `unpruned_flat`: Phase 1 `R3_RangeRed_LinInterp_Conv` (`exp16_rangered_conv` from `discover.py`). (`R1_Split2_Flat` also reported as the parallel fast-delay reference.)
   - `pruned_struct`: **NEW** cone-verifiable (`k ≤ 10`) `R3` with pruned `log2(e)` constant-multiplier + pruned `c1 * dx` + CSA reduction + 5-stage structural barrel shifter (`shr_16/8/4/2/1`), formally proved end-to-end in Lean 4.19.0 against `Real.exp`.
   - `pruned_flat`: exact same pruned `R3` arithmetic flattened by ABC.
3. **Benchmark 3 — `rsqrt16` (`1 / √m`, `m ∈ [1, 4)` via `x = {e0, frac[14:0]}`, `2^16` inputs, output `U1.16`, spec `≤ 2^-16 = 1.0 ULP` faithful rounding):**
   - `unpruned_flat`: winning flat behavioral RTL from automated parameter search meeting `≤ 1.0 ULP` with standard Verilog `*` and `-`.
   - `pruned_struct`: **NEW** error-budget-pruned limb/CSA cone-verifiable (`k ≤ 10`) `rsqrt16`, formally proved end-to-end in Lean 4.19.0 against `1 / Real.sqrt`.
   - `pruned_flat`: exact same pruned `rsqrt16` arithmetic flattened by ABC.

### 1.3 Locked Pass / Partial / Fail Decision Criteria
- **Mandatory Formal Gate (must pass before PPA is even scored):**
  - All 3 new/upgraded structural netlists (`exp24_csa`, `exp16_r3`, `rsqrt16`) compile end-to-end in Lean 4.19.0 with `#print axioms` strictly `[propext, Classical.choice, Quot.sound]` (zero `native_decide`, zero `Lean.ofReduceBool`, zero `sorryAx`).
  - All 3 pass `3/3` planted gate-level fault negative controls proved `false` in Lean's kernel (`9/9` new faults rejected).
- **Commercial PPA Gate (Post-OpenROAD P&R Area & Parasitic-Extracted Delay):**
  - **PASS (Commercial PPA Wedge Supported):** On at least **2 of 3** benchmarks, `pruned_struct` achieves **post-P&R area `≤ 1.00× unpruned_flat`** AND **post-P&R delay `≤ 1.10× unpruned_flat`**, AND the pure hierarchy tax (`pruned_struct / pruned_flat`) is `≤ 1.15×` on area and `≤ 1.15×` on delay.
  - **PARTIAL (Pruning Pays Area or Delay, But Hierarchy Tax Remains Real):** `pruned_struct` beats `unpruned_flat` on post-P&R area on `≥ 2/3` benchmarks (or stays within `1.05×` area and `1.15×` delay), while `pruned_struct / pruned_flat` exceeds `1.15×` on area or delay. Interpretation: *error-budget pruning is a genuine PPA win (even as flat RTL), while kernel-checked cone verifiability still carries a measurable structural overhead compared to flattening the same pruned math.*
  - **FAIL / STOP (No Commercial PPA Wedge):** `pruned_struct` loses to `unpruned_flat` on post-P&R area on `≥ 2/3` benchmarks OR exceeds `1.20×` post-P&R delay on `≥ 2/3` benchmarks. Interpretation: **STOP pitching PPA advantage for verified cone-cut hardware**; keep the system strictly as a zero-axiom formal-verification research / high-assurance artifact (and decouple the flat pruning optimizer from structural verification).

---

## 2. Measured KT-1 Results (Post-Codex Independent Audit)

*Provenance disclosure:* Section 1 was drafted before running KT-1, but this combined file remained untracked in git until after KT-1 completed, so git commit history does not independently timestamp the pre-run freeze. An independent adversarial audit by Codex (`t14h`, `/dev/shm/codex_kt1_audit.md`) verified all 3 Lean `.olean` theorems/axioms, re-compiled `AigCore.lean` byte-for-byte, re-emitted all 3 proved `.aag` files identically from Yosys, re-parsed all 17 OpenSTA/OpenROAD logs, and caught a functionally invalid unproved control (`exp24_pruned_flat_behav`, quarantined below).

### 2.1 Locked Gate Verdict (Scored Strictly Against Section 1.3)

| Gate | Locked Criterion | Measured Outcome | Verdict |
|---|---|---|---|
| **Mandatory Formal Gate** | `3/3` zero-extra-axiom Lean 4.19.0 kernel proofs (`[propext, Classical.choice, Quot.sound]` only) + `9/9` negative controls proved `false` | `3/3` proved (`exp24_csa`, `exp16_r3`, `rsqrt16`), `9/9` controls rejected (`[propext]` each: 3 gate-inversion, 3 port-metadata swap, 3 output-toggle), `15/15` automated tests pass (`0` skipped) | **PASS** |
| **Commercial PPA Gate** | On `≥ 2/3` benchmarks, `pruned_struct` achieves global-route area `≤ 1.00× unpruned_flat` AND delay `≤ 1.10×`, with pure hierarchy tax `≤ 1.15×` on both; FAIL if `pruned_struct` loses on area on `≥ 2/3` | `exp24_csa`: **`0.9532×` area, `0.9330×` delay** (`0.9181×` vectorless power; hierarchy tax `1.0988×` area / `0.9807×` delay vs same-topology `pruned_flat_csa` — meets all 4 criteria).<br>`exp16_r3`: **`1.2199×` area (`+22.0%`), `1.0410×` delay** (FAIL; hierarchy tax `1.3232×` area / `1.1029×` delay).<br>`rsqrt16`: **`1.0771×` area (`+7.7%`), `0.9816×` delay** (FAIL; hierarchy tax `1.1644×` area / `1.0308×` delay).<br>`pruned_struct` loses on global-route area on **`2/3`** benchmarks. | **FAIL / STOP** |

**Honest Interpretation (No Moving Goalposts):**
- **STOP pitching a commercial PPA advantage for cone-cut structurally verified math IP.** At 16-bit (`exp16_r3` and `rsqrt16`), keeping `(* keep_hierarchy *)` `k ≤ 10` cone boundaries adds `+16.4%` to `+32.3%` pure hierarchy area tax (`pruned_struct / pruned_flat`), which outweighs the `-7.5%` to `-7.8%` area saved by pruning.
- **What actually survived scrutiny:**
  1. **Three functionally verified flat arms beat their unpruned references on both global-route area and delay:** `exp24_csa_flat` (**`-13.3%` area / `-4.9%` delay**, verified bit-identical to proved `exp24_csa` across all `16,777,216` inputs), `exp16_r3_pruned_flat` (**`-7.8%` area / `-5.6%` delay**, exhaustive `65,536` match), and `rsqrt16_pruned_flat` (**`-7.5%` area / `-4.8%` delay**, exhaustive `65,536` match). *(Note: `exp24_pruned_flat` [ripple-flat] also matches exhaustively and saves `-15.2%` area, but loses `+12.5%` delay; and on `exp16_r3`, the pruned design also changes the constant multiplier from `189097/2048` to `23637/256` and multiplier topology, so pruning alone is not isolated from implementation choice.)*
  2. **On the single 24-bit benchmark tested (`exp24_csa`),** `pruned_struct_csa` clears all four Section 1.3 criteria simultaneously (`0.9532×` area, `0.9330×` delay, `1.0988×` area / `0.9807×` delay vs same-topology `pruned_flat_csa`). One 24-bit datapoint does **not** establish a general `≥24-bit` crossover rule across unseen function families.
  3. **Disqualified control (`exp24_pruned_flat_behav`):** Codex's independent 24-bit sweep caught a silent Verilog bitwidth-truncation bug in self-sized products inside concatenations in `exp24_pruned_flat_behav.v` (`11,517,440` differing words vs proved `exp24_csa`; `471,316.1 ULP` error at `x = 65535` vs the `2.0 ULP` limit). That row is quarantined below and all prior `-28.5%` / `25%` / `1.333×` comparisons against it are **withdrawn**.
- **Next technical step (if pursued for research):** Build a kernel-checked equivalence certificate from proved structural logic to the smaller/faster flat netlist (gated by exhaustive/formal equivalence on every benchmarked arm), rather than paying structural hierarchy tax on 16-bit blocks.

---

### 2.2 OpenSTA + OpenROAD Global-Route Estimates (IHP SG13G2 130 nm)

All arms were synthesized with Yosys 0.69 + ABC (`typical 1.20 V, 25 °C` Liberty) and evaluated with identical OpenSTA 2.7.0 + OpenROAD (`2026-02-17`) scripts (`sta_pnr.py`: `sg13g2_buf_4` drivers, `0.05 pF` loads, `CoreSite`, 50% initial floorplan, Metal2–Metal5 global routing, `repair_design`, `estimate_parasitics -global_routing`; final utilization `53–56%`). **Scope disclosure:** these are **global-route parasitic estimates** (not detailed routing, extracted SPEF, DRC closure, registered timing, or multi-corner signoff), and **power numbers are vectorless default estimates** (no workload trace, clock, or glitch simulation; do not interpret as physical operating mW). Exploratory Phase 1 numbers in Section 1.1 (`15.20 / 11.91 ns` and `13.10 / 4.88 ns`, actually `2.69×` unrounded) omitted driver/load constraints and are not pooled with the constrained table below.

| Benchmark | Arm | Valid? | Synth Cells | Synth Area (µm²) | AIG ANDs | Pre-Route STA Delay (ns) / Vectorless Power (mW) | Global-Route Area (µm²) | Area vs `unpruned_flat` | Global-Route Delay (ns) | Delay vs `unpruned_flat` | Vectorless Power (mW) | RSZ Bufs |
|---|---|:---:|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|
| **`exp24`** (`2^24`, `≤ 2.0 ULP`) | `unpruned_flat` | Yes (sample*) | `4,860` | `49,158.2` | `7,976` | `12.5573 / 101.49` | `52,589.0` | `1.000×` | `15.4271` | `1.000×` | `107.69` | `472` |
| | `pruned_struct_ripple` (Ph1) | Yes (proved) | `4,506` | `44,884.5` | `7,404` | `15.7213 / 94.833` | `48,258.0` | `0.918×` (`-8.2%`) | `18.2751` | `1.185×` (`+18.5%`) | `104.48` | `464` |
| | **`pruned_struct_csa` (PROVED)** | **Yes (proved)** | **`4,767`** | **`46,706.8`** | **`7,714`** | **`12.2363 / 90.045`** | **`50,128.0`** | **`0.953×` (`-4.7%`)** | **`14.3935`** | **`0.933×` (`-6.7%`)** | **`98.865` (`-8.2%`)** | **`470`** |
| | `pruned_flat_csa` | Yes (16.8M eq) | `4,452` | `42,762.8` | `7,004` | `12.2123 / 82.397` | `45,619.0` | `0.867×` (`-13.3%`) | `14.6765` | `0.951×` (`-4.9%`) | `87.423` | `393` |
| | `pruned_flat_ripple` | Yes (16.8M eq) | `4,298` | `41,740.2` | `6,744` | `14.3980 / 91.269` | `44,611.0` | `0.848×` (`-15.2%`) | `17.3497` | `1.125×` (`+12.5%`) | `95.441` | `395` |
| | ~~`pruned_flat_behav`~~ | **INVALID†** | ~~`3,494`~~ | ~~`34,920.6`~~ | ~~`5,782`~~ | ~~`13.3767 / 47.503`~~ | ~~`37,616.0`~~ | *disqualified* | ~~`15.4133`~~ | *disqualified* | ~~`52.828`~~ | ~~`371`~~ |
| **`exp16_r3`** (`2^16`, `≤ 49/64 ULP`) | `r1_split2_flat` (fast ref) | Yes (65k eq) | `2,594` | `26,178.8` | `4,226` | `5.4169 / 21.738` | `27,960.0` | `1.231×` | `6.8283` | `0.481×` | `25.18` | `245` |
| | `unpruned_flat` (`R3` Ph1) | Yes (65k eq) | `2,095` | `21,474.5` | `3,449` | `13.5683 / 157.83` | `22,711.0` | `1.000×` | `14.1975` | `1.000×` | `182.49` | `170` |
| | **`pruned_struct` (CSD-7+CLA, PROVED)** | **Yes (proved)** | **`2,608`** | **`26,080.8`** | **`4,094`** | **`13.1517 / 120.70`** | **`27,706.0`** | **`1.220×` (`+22.0%`)** | **`14.7802`** | **`1.041×` (`+4.1%`)** | **`162.96` (`-10.7%`)** | **`223`** |
| | `pruned_flat` (CSD-7+CLA flat) | Yes (65k eq) | `2,110` | `19,883.7` | `3,215` | `11.8822 / 124.29` | `20,938.0` | `0.922×` (`-7.8%`) | `13.4010` | `0.944×` (`-5.6%`) | `143.10` | `145` |
| | `pruned_struct_compact` (ripple) | Yes (65k eq) | `2,471` | `24,266.7` | `3,854` | `15.7446 / 91.819` | `25,957.0` | `1.143×` (`+14.3%`) | `16.7189` | `1.178×` (`+17.8%`) | `124.06` | `232` |
| | `pruned_flat_compact` | Yes (65k eq) | `2,049` | `19,290.8` | `3,148` | `12.1324 / 121.38` | `20,446.0` | `0.900×` (`-10.0%`) | `13.8557` | `0.976×` (`-2.4%`) | `139.40` | `159` |
| **`rsqrt16`** (`2^16`, `≤ 1.0 ULP`) | `unpruned_flat` (`0.922 ULP`) | Yes (65k eq) | `1,352` | `13,128.8` | `2,234` | `5.9107 / 8.9402` | `14,401.0` | `1.000×` | `7.0376` | `1.000×` | `10.706` | `175` |
| | **`pruned_struct` (`0.930 ULP`, PROVED)** | **Yes (proved)** | **`1,477`** | **`14,304.2`** | **`2,411`** | **`5.6814 / 9.4772`** | **`15,511.0`** | **`1.077×` (`+7.7%`)** | **`6.9078`** | **`0.982×` (`-1.8%`)** | **`11.135` (`+4.0%`)** | **`166`** |
| | `pruned_flat` (same math flat) | Yes (65k eq) | `1,295` | `12,231.1` | `2,088` | `5.5553 / 7.1549` | `13,321.0` | `0.925×` (`-7.5%`) | `6.7011` | `0.952×` (`-4.8%`) | `8.6682` | `150` |
| | ~~`pruned_struct_compact`~~ | **INVALID‡** | ~~`1,432`~~ | ~~`13,871.8`~~ | ~~`2,360`~~ | ~~`6.3929 / 6.1666`~~ | ~~`15,210.0`~~ | *disqualified* | ~~`7.8592`~~ | *disqualified* | ~~`7.5301`~~ | ~~`184`~~ |

- *\*`exp24` `unpruned_flat` passed the 8,211-vector 60-digit `Decimal` check in Codex's audit (not formally proved in Lean); `pruned_flat_csa` and `pruned_flat_ripple` match the proved `exp24_csa` `.aag` on all `16,777,216` inputs.*
- *†`exp24_pruned_flat_behav` disqualified by Codex audit: self-sized Verilog products inside concatenations truncate operands (`11,517,440` differing 24-bit words vs proved `exp24_csa`; `471,316.1 ULP` error at `x = 65535`). Retained struck-through for audit traceability only.*
- *‡`rsqrt16_compact` disqualified: exploratory ripple-adder variant using the pre-fix `-0.72` table offset (`1.0116217 ULP > 1.0 ULP` at `x = 363`). Retained struck-through for traceability only.*

#### Pure Hierarchy Tax Summary (Same-Topology `pruned_struct / pruned_flat`)
- **`exp24_csa` vs `pruned_flat_csa`:** `1.0988×` area (`+9.9%`) and `0.9807×` delay (`-1.9%`).
- **`exp16_r3` vs `pruned_flat`:** `1.3232×` area (`+32.3%`) and `1.1029×` delay (`+10.3%`).
- **`rsqrt16` vs `pruned_flat`:** `1.1644×` area (`+16.4%`) and `1.0308×` delay (`+3.1%`).

---

### 2.3 Zero-Extra-Axiom Lean 4.19.0 Formal Proofs & Negative Controls

All three KT-1 circuits were verified from their flattened technology-mapped ASCII AIGER (`.aag`) strings inside Lean 4.19.0's kernel via `decide +kernel` (no `native_decide`, no `Lean.ofReduceBool`, no external SAT solver, no Python code in the TCB for the `.aag`-to-reals theorem). **TCB scope disclosure:** the Lean theorem binds the embedded `.aag` string under `AigCore.lean`'s parser and evaluator semantics (`AigCore.olean` SHA-256 `c6a71870cb85fcde7acd1cf30a603d8eb30eb7d9b90c127282333a1b3b2215da`); it does not formally verify Liberty timing/power models, RTL-to-gate synthesis equivalence outside Yosys, post-route buffering, or fabricated silicon. As Codex noted, `parseWith` in `AigCore.lean` should be hardened (strict `"aag "` header, unique complete symbols before comments, strict EOF/comment boundary) before any external interchange-verifier use; all 3 canonical `.aag` artifacts independently passed strict structural checks and Yosys byte-identical re-emission.

| Benchmark & Script | Input Space | Proved Real-Analysis Bound | Proved `.aag` SHA-256 (prefix) | Cones (`max k`) | Lean Proof Build | 3-Control Reject Time | Exact `#print axioms` Output | Negative Controls (gate / metadata / output) |
|---|---:|---|---|---:|---:|---:|---|---|
| **`exp24_csa`** ([prove_exp24_csa.py](../../experiments/verified_math_hw/prove_exp24_csa.py)) | `2^24` (`16,777,216`) | `\|(circuit aagExp24Csa x : ℝ) / 2^24 - Real.exp (-(x / 2^20))\| ≤ 1 / 2^23` (`2.0 ULP`) | `2711facf6107…` | `132` (`k ≤ 10`) | `446.51 s` | `201.21 s` | `[propext, Classical.choice, Quot.sound]` | `3/3` proved `false`, `[propext]` each |
| **`exp16_r3`** ([prove_exp16_r3.py](../../experiments/verified_math_hw/prove_exp16_r3.py)) | `2^16` (`65,536`) | `\|(circuit aagExp16R3 x : ℝ) / 2^16 - Real.exp (-x / 4096)\| ≤ 49 / 2^22` (`49/64 ULP`) | `b7b5982a92aa…` | `152` (`k ≤ 9`) | `321.01 s` (`246.04 s` spec + `74.97 s` proof) | `128.64 s` | `[propext, Classical.choice, Quot.sound]` | `3/3` proved `false`, `[propext]` each |
| **`rsqrt16`** ([prove_rsqrt16.py](../../experiments/verified_math_hw/prove_rsqrt16.py)) | `2^16` (`65,536`) | `\|(circuit aagRsqrt16 x : ℝ) / 2^16 - 1 / Real.sqrt (rsqrtInput x)\| ≤ 1 / 2^16` (`1.0 ULP` on discrete `[1,2)` step `2^-15`, `[2,4)` step `2^-14` grid) | `f1abad6f2a04…` | `26` (`k ≤ 10`) | `235.17 s` | `75.96 s` | `[propext, Classical.choice, Quot.sound]` | `3/3` proved `false`, `[propext]` each |

**Numerical Corner Catch on `rsqrt16`:**
- The initial `-0.72` table offset had a `1 / 65,536` corner violation at `x = 363` (`1.0116217 ULP > 1.0 ULP`, independently reproduced on the old `rsqrt16_compact` netlist by Codex). Changing the table offset to `-1.00` reduced worst-case error to `0.9302052 ULP` (at `x = 1903`, `0 / 65,536` violations), after which `rsqrt16_pruned_struct` was re-synthesized, re-evaluated in OpenROAD, and proved end-to-end.

**Negative-Control Scope:**
- Each benchmark checks 3 concrete `.aag` mutations — 1 internal gate fanin polarity inversion, 1 `i0`/`i1` port-symbol metadata swap, and 1 output literal inversion — proving `checkCircuitCones ... = false` with axioms strictly `[propext]`. These verify checker rejection on gate, metadata, and output mutations (not arbitrary fault-injection coverage).

**Automated Test Suite (`python3 -m unittest tests/test_verified_math_hw.py -v`):**
- **`15/15` PASS, `0` skipped** — live-auditing exact `#print axioms` sets on all 6 compiled `.olean` suites (`mul19`, `sigmoid16`, `exp24`, `exp24_csa`, `exp16_r3`, `rsqrt16`) and all `18/18` negative controls (`[propext]` exact), plus `x = 65535` (`exp24`) and `x = 363` (`rsqrt16`) regression vectors and KT-1 JSON ledger checks.
