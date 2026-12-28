# Adversarial audit: R2 Shots 1–4 and the SpaceX SEU benchmark

- **Commits:** `c5bf08b`, `9744830` on `main`. Date: 25 December 2026.
- **Method:** I read the RTL, Tcl, scripts, ledgers and reports, then re-ran the tools on the surviving artifacts in `/dev/shm`. No repository file was modified.
- **Evidence labels:** **[RAN]** means I executed it. **[READ]** means it follows from the source. **[EST]** is an estimate.
- **Paths:** `4way/` = `hardware/r2_tile/r2_4way_pnr/`, `ihp/` = `hardware/r2_tile/ihp_sram_tile/`, `seu.py` = `experiments/r2_space_edge/spacex_seu_vision_bench.py`, `log4.py` = `experiments/r2_log4/log4_killtest.py`. Reports are in `docs/research/`.

---

## 1. Executive verdict

| Item | Verdict | Why |
|---|---|---|
| **Shot 2**: 45 nm tiles | **CAVEATED** | The layouts are real, and Log8 beating INT8 survives every check I ran. "Fair", "dual mode is free" and "beats FP8" do not hold. The FP8 baseline is handicapped, one row has the wrong stimulus, and power omits all glitches. |
| **Shot 1**: W4-Log4 | **FLAWED** (headline) | The `g64` result does not replicate: on 8 new seeds it ties INT4-g32 (4 wins, 4 losses). `g32` does look promising. A 7B evaluation is justified; the accuracy claims are not. |
| **Shot 3 prep**: F2 `B=4` | **FALSIFIED** ("Ready") | Context 3 fails its address check at start, **every time**. No end-to-end `B=4` simulation exists. Do not spend AWS money yet. |
| **Shot 4**: IHP SRAM tile | **FLAWED** | The macros are really exercised and the Liberty leakage value is correct. But the SRAMs have no power connection, 134 electrical-limit violations are undisclosed, and energy per MAC is understated by 28.5%. |
| **TT bring-up: `selftest`** | **PASS** (RTL simulation) | Reproduces `(38001, 38976)` exactly. Its opcode documentation is wrong. |
| **TT bring-up: `power_loop`** | **FALSIFIED** | It performs 4 MAC cycles, then idles. It would report idle power as "active 50 MHz power". |
| **SpaceX SEU benchmark** | **FLAWED**; the INT8 claim is **FALSIFIED** | The 18-point win over INT8 disappears when inputs are standardized. Sign-magnitude INT8 ties Log8. The FP8 "crash" uses NaN behaviour that the project's own FP8 RTL does not have. |

**Claims to withdraw now**
1. `B=4` is "Ready for 1-Command AWS F2 Vivado Build & Board Run".
2. Log8 is "+18.2 pts over INT8" on telemetry, and "1.68× lower p99 than INT8" as a property of log arithmetic.
3. `g64` Log4 improves NLL "3.7×" over INT4 and "more than offsets" its compute penalty.
4. Dual mode is "essentially FREE".
5. The "50 MHz power kit".
6. IHP leakage "retires" the 45 nm leakage problem.

---

## 2. Shot 2 deep dive

### 2.1 What holds up

- **[READ]** All tiles share the same input registers, one pipeline stage, `clear`/`acc_en` gating, 32-bit accumulators and XOR output fold.
- **[RAN]** All six 8-bit and FP8 stimulus files regenerate byte for byte. The zero-delay power of every row reproduces, except `log4_step4`, which I deliberately corrected (F2).
- **[READ]** Setup, hold, slew, capacitance, fanout, DRC and antenna reports are clean for all routed tiles. I found no hidden violation.
- **[READ]** STA uses a propagated clock, extracted parasitics and fully annotated activity.
- **[RAN]** **Log8 vs INT8 is robust.** The direction survives a fused INT8 MAC, 24-bit accumulators, tighter synthesis timing, per-row scaling and approximate glitch modelling.

### 2.2 Findings, by impact

#### F1. Reported power excludes all glitch energy
- `run_r2_4way_pnr.sh:26` builds simulation cells from Liberty with no delays. The gate-level VCD therefore has at most one transition per net per cycle.
- Multipliers, barrel shifters and carry chains glitch heavily. "0 unannotated pins" does not detect this.
- **[RAN]** I re-simulated the same routed netlists with approximate per-cell-type delays (12–90 ps, no wire delay) and re-ran the repo's power stage. All runs kept exact RTL parity.

| Tile | Published-method pJ/MAC | With approximate glitches |
|---|---:|---:|
| `r2_log8` | 1.514 | 2.545 |
| `r2_dual` (8-bit mode) | 1.525 | **3.272** |
| `r2_dual` (4-bit mode) | 1.424 | 2.794 |
| `r2_log4_opt` | 1.423 | 2.339 |
| `r2_log4_step4` (corrected stimulus) | 1.368 | 2.594 |
| `int8_booth` | 1.667 | 3.698 |
| `fp8_e4m3` | 1.475 | 2.891 |
| `w4int4_a8int8` | 1.132 | 2.206 |

- **Absolute pJ/MAC values may be low by roughly 1.6–2.2×.** My delays are a sensitivity test, not signoff. SDF simulation is needed for real numbers.
- This partly **helps R2**: Log8's lead over INT8 grows from 9% to 31%, and it moves from 2.6% worse than FP8 to 12% better.
- It also **breaks the dual-mode claim** (F3).

#### F2. `log4_step4` was driven with the wrong weight codes
- `run_r2_4way_pnr.sh:140` feeds `w_log4_4b.hex`, which `gen_matched_vectors.py:87` encodes with the **Log4-Opt** table. The step4 tile decodes a different table (`r2_4way_tiles.sv:64-71`).
- **[RAN]** 14.1% of the codes differ. Weight error is 0.219 as driven, 0.188 with correct codes.
- The published `1.3991 pJ/MAC` is therefore not a matched-stimulus result. Corrected: **`1.3681`**. The error hurt R2, but it falsifies "one identical physical stimulus".
- Parity could not catch it, because RTL and gates received the same wrong input.

#### F3. "Dual mode is FREE" is not supported
- **Area:** the smaller dual area is real but is not "P&R packing", as `R2_4WAY_POST_ROUTE_SILICON.md:29` says. It is already smaller **before** placement: `12,994` vs `13,186 µm²` in the two `map.log` files.
- The dual tile contains the Log8 function plus an expander, mux and mode register, so a smaller result is Yosys/ABC heuristic variance. It is **not dead logic**: both modes pass gate parity.
- **Fmax:** the report omits a **9.7% drop** (`393.5` vs `435.5 MHz`). With a 4 µm larger die, I measured `407.0` vs `429.9`, a 5.3% drop.
- **Energy:** in 8-bit mode, the glitch-aware estimate is **28.5% worse** than plain Log8. The expander and mux sit in front of the exponent adder and are a plausible source, not a confirmed one.
- **Correct wording:** "no measurable area cost; 5–10% lower Fmax; energy cost unresolved until SDF simulation".

#### F4. The FP8 baseline was handicapped by `-booth`
- Booth encoding suits wide multipliers. FP8 uses a 4×4 one, where it adds area.
- **[RAN]** I routed FP8 without `-booth` using the same flow, with 0 DRC:

| | FP8 published | **FP8 without `-booth`** | R2 Log8 |
|---|---:|---:|---:|
| Area (µm²) | 13,023 | **12,843** | 13,374 |
| Fmax (MHz) | 387.7 | **408.0** | 435.5 |
| pJ/MAC (zero-delay) | 1.4754 | **1.4347** | 1.5141 |

- Log8 is then **4.1% larger**, uses **5.5% more energy** and is **6.7% faster**, not 12.35% faster.
- The dual tile's 4-bit "−3.5% vs FP8" shrinks to **−0.8%**, which is noise. It also compares 4-bit weights with 8-bit weights.

#### F5. Is the FP8 core correct?
- **Correct [READ]:** hidden bit, subnormals (`ex = 1`, hidden = 0) and exponent alignment (`r2_4way_tiles.sv:107-113`).
- **Not OCP-complete:** `0x7F`/`0xFF` are not treated as NaN. They compute as ±480.
- **Not a full FP8 MAC:** products are truncated into fixed point, with no float accumulation. That is the right design for this comparison but should be labelled "FP8-in, fixed-point accumulate".
- **Scale mismatch:** peak × peak lands at `3.06` in Q14, while Log8 lands at `1.0`. FP8 gets about 1.6 more bits of product resolution and a 16-bit term instead of 15.
- **INT8 has no shifter by design.** That is a genuine INT8 advantage, not unfairness.

#### F6. INT8 and INT4 are fair but not fully "steelmanned"
**[RAN]** Per-PE synthesized area (µm², `-D 5000`):

| PE | 32-bit acc. | 24-bit acc. |
|---|---:|---:|
| Log8 | 724 | 609 |
| INT8 Booth, separate adder (as shipped) | 795 | 666 |
| INT8 Booth, **fused** multiply-add | **764** | **653** |
| FP8 with Booth / **without** | 743 / **710** | 617 / **588** |
| INT4×8, separate / **fused** | 654 / **640** | 541 / **512** |

- Fusing the adder cuts Log8's PE-area lead over INT8 from 8.9% to **5.3%**. The lead survives.
- The shared 32-bit accumulator dilutes every difference. A 12-bit INT4 product summed over 32 terms needs 17 bits, so INT4 pays for the most unused width.

#### F7. The stimulus is not the `g32` regime it is used to support
- `gen_matched_vectors.py:70-72` applies **one** scale to 32 cycles × 16 rows = **512 weights**. The accuracy results use one scale per 32 weights.
- **[RAN]** This makes **41.6%** of INT4 weights zero, vs 20.6% with true per-row `g32`. For Log4-Opt it is 31.9% vs 14.7%.
- With true `g32` scaling, INT4's energy lead over the dual tile narrows (zero-delay: +25.8% to +18.3%). The dual tile's lead over published FP8 flips from −3.5% to **+2.9%**.
- "Realistic LLM" is also unsupported. These are independent Student-t samples, not captured tensors, so real correlation and toggle rates are absent.

#### F8. No group-scale hardware in any tile
- Tiles end at `y_fold`, an XOR of accumulators (`r2_4way_tiles.sv:143-145`). There is no scale memory, dequantizer, cross-group accumulator or activation encoder.
- "0 multipliers" therefore describes the **inner loop only**. The software kernel multiplies by float scales `sx * sw` for every group.
- This cost is roughly equal for Log4-g32 and INT4-g32, so it does not change that ranking. It dilutes every percentage.
- **[EST]** One low-precision multiply plus one FP32 add per group is about 2–5 pJ at 45 nm: **0.06–0.16 pJ/MAC at `g32`**, half that at `g64`. The most `g64` could save is about 0.08 pJ/MAC, against a 0.24–0.29 pJ/MAC deficit to INT4.

#### F9. The "HBM offsets the INT4 deficit" argument fails on its own numbers
- `R2_4WAY_POST_ROUTE_SILICON.md:32` credits a 0.25 bit/weight saving, worth ~1.0 pJ/weight **at `B=1`**.
- These tiles are `B=4`, so the saving is `0.248 pJ/MAC`. The deficit is `0.267` (step4, as published) or `0.292` (dual). **It does not offset.**
- The argument also mixes designs: compute energy from step4, accuracy from Log4-Opt.
- It compares Log4 at `g64` with INT4 at `g32`. INT4 at `g64` gets the same saving and was never tested.
- The accuracy half of the argument does not replicate (section 3.1).

#### F10. "EXACT parity" is a weak check
- One 128-bit value is compared at the end. `clear` fires every 32 cycles, so only the **last 32 of 512** cycles matter, and four rows are XORed together.
- RTL is compared with its own netlist. Nothing in the flow checks the RTL against the Python/C++ model.
- `iverilog` errors are discarded (`2>/dev/null`), and a missing "Unannotated pins" line defaults to `0` (`run_r2_4way_pnr.sh:126`). That check fails open.

#### F11. Noise floor and provenance
- **[RAN]** Enlarging the die by 4 µm moved Fmax by **1.3%** (Log8) and **3.4%** (dual), and energy by about 0.5%.
- So **"+1.80% Fmax vs INT8" is noise**, and differences under about 3% should not be ranked. Fmax also comes from a 5 ns target, not from pushing each design to its limit.
- Routed databases, logs and VCDs exist only in `/dev/shm` and vanish on reboot. I found no script that writes the ledger JSON. The regression tests only re-check numbers in that JSON.

### 2.3 Direct answers to your Shot 2 questions

| Question | Answer |
|---|---|
| a) Apples to apples? | Structure yes. Synthesis options (F4), step4 stimulus (F2) and scaling regime (F7) no. |
| b) Real FP8? | Subnormals, hidden bit and alignment are right; no NaN. It was handicapped by Booth, not favoured. |
| c) Group scaling included? | No (F8). INT4 keeps its energy and area lead once it is added. |
| d) Stimulus and flow sound? | Timing, DRC and annotation are clean. Glitches are missing (F1) and one row is mis-encoded (F2). |
| e) Dual smaller than Log8? | Synthesis heuristic variance. Not a bug, not dead logic, not P&R packing. |

---

## 3. Shots 1, 3 and 4

### 3.1 Shot 1: W4-Log4

**The kernel is faithful per PE [READ].** The C++ `real_log8_matmul_i32` matches the RTL's code addition, 8-entry table, truncating shift and zero handling. It does not model a complete system: group results are scaled and summed in float32.

**The `g64` headline does not survive statistics**
- The published 3 seeds (paired, 95% CI) already show no significant win:
  - `g64` − INT4-g32: `−0.0026 ± 0.0052`
  - `g64` − BF16: `+0.0010 ± 0.0108`
  - Log4-g32 − INT4-g32: `−0.0011 ± 0.0067`
- Coarser INT4 (per-row) also "beats" finer INT4 (`g32`) there, a clear sign of noise.
- **[RAN]** I ran 8 new seeds with the repo's own training and evaluation code, and added the missing `g64` baselines:

| Arm | Mean ΔNLL vs BF16 | 95% CI |
|---|---:|---:|
| **Log4-Opt g32** | **+0.00080** | ±0.00151 |
| NF4 g32 (A16) | +0.00178 | ±0.00191 |
| **Log4-Opt g64** | **+0.00258** | ±0.00185 |
| FP4 g64 | +0.00322 | ±0.00362 |
| INT4 g32 | +0.00329 | ±0.00273 |
| NF4 g64 (A16) | +0.00334 | ±0.00153 |
| INT4 g64 | +0.00355 | ±0.00279 |
| INT4 per-row | +0.00410 | ±0.00403 |

- **`g64` vs INT4-g32: `−0.0007 ± 0.0025`, 4 wins and 4 losses.** The "3.7×" claim is not reproduced.
- **`g64` beating `g32` was noise.** The order reverses on the new seeds.
- **Good news:** Log4-**g32** beat INT4-g32 on 7 of 8 seeds (`−0.0025 ± 0.0031`). That is promising but not yet significant, and I made several comparisons.

**Other flaws**
- **Activation scaling is unequal.** `log4.py:158-163` re-normalizes activations **per group** for Log4 only; every other arm gets one scale per row. **[RAN]** The effect is small (`0.0002 ± 0.0006`), but the hardware cost is real and unreported.
- **`4.25 b/w` counts weight metadata only**, at 16 bits per scale. It omits those per-group activation scales.
- **The docstring promises INT4, FP4 and NF4 at `g64`** (`log4.py:15-16`). Suite B never ran them.
- **LoRA-QAT lacks a control.** All arms beat BF16 by about 0.012 because they got 60 more training steps. A BF16 + LoRA arm is required.
- **The model is barely trained:** 250 steps, about 2.07 nats/byte. Differences of 0.001 nats say little about 7B models.
- **The gate is not a kill-test.** It allows Log4 to be 0.005 nats **worse** than INT4 and ignores variance. Gate and results share one commit, so "pre-registered" cannot be verified.
- **The heavy-tail claim is selective.** FP4 (`0.0989`) beats Log4-Opt (`0.1034`) there, and at per-row scaling Log4-Opt degrades to `0.205`, vs `0.176` for FP4.

**Verdict:** "PURSUE a 7B evaluation of `g32`" is reasonable. "PURSUE silicon" and every `g64` claim are not.

### 3.2 Shot 3 prep: F2 `B=4`

#### Blocker: context 3 fails at start
- `quad.sv:7` keeps `KV_CAP=65536`. Each context then reserves `65536 × 28 × 4 KiB` = **7 GiB**.
- `smoke.sv` places the four contexts only **4 GiB** apart (`kv_base` = 0, 4, 8, 12 GiB).
- `kv.sv:38-39` rejects any base whose reservation passes 16 GiB. Context 3 would end at 19 GiB.
- **[RAN]** The real `r1_external_kv` module with the shipped parameters:

```
ctx0 base=000000000 config_ok=1 fault=0
ctx1 base=100000000 config_ok=1 fault=0
ctx2 base=200000000 config_ok=1 fault=0
ctx3 base=300000000 config_ok=0 fault=1 state=8 (FAILED)
```

- `quad.sv:73` ORs that fault into the top level, so `host.c:248` would exit with "core or AXI fault". The build money would be wasted.
- `dual.sv:7-8` documents this constraint for `B=2`. It was lost in the copy.
- Contexts 0–2 also have **overlapping** reservations above position 37,449, a silent corruption risk on long runs.
- **Fix:** `KV_CAP ≤ 37,449`. **[RAN]** `32768` passes for all four contexts. Add an elaboration-time assertion.

#### The five "passed" gates could not have found it

| Gate | What it really tested |
|---|---|
| 1, 2: lint | `-Wno-fatal` is set and "clean!" prints unconditionally. The `B=4` log has 78 warnings, 42 of them width warnings. |
| 3: zero multipliers | The header promises `hbm_bank` with `BATCH=4`, the mux and the arbiter. Only the PE was checked. |
| 4: write mux | Reasonable stress test. I found no protocol bug in the mux. |
| 5: read arbiter | Every burst is **one beat**, with `ready` always high. Real KV page reads are 128 beats, so half-line unpacking, stalls and DRAIN are untested. |

- `test_shot3_f2_b4_files_present` only checks files and strings.
- `atg.cpp` and `sim_b2.cpp` have no `B=4` support. `atg.cpp` would expect the `B=2` signature.

#### Other gaps
- **Contexts 2 and 3 are never verified.** `passed` (`atg.sv:247`) and `host.c:255` check only contexts 0 and 1; the others are just printed. Wrong tokens would still give `R1 PASS`.
- **URAM is under-reported.** The report counts scratch only (312, 32.5%). Adding `B=4` bank stores (`16 × 16 = 256`) and the 20 others seen at `B=2` gives about **588 (61%)** [EST]. The same method reproduces the measured `B=2` total of 368.
- **LUTs are the main risk, and the report gives no `B=4` figure.** Sixteen `B=4` banks alone map to `891,296` LUTs (**68.4%**). Scaling from the routed `B=2` build suggests **about 74%** before two more executors [EST]. `B=2` closed with only `+0.038 ns` at 100 MHz.
- **The speed projection contradicts its own premise.** Linear scaling from 244.4 and 335.7 ms gives **518 ms** (64.8 ms/decision), not "425–460 ms". All eight read lanes also share a single-outstanding DDR reader, so it could be worse.
- **The RTX 4090 ratio** compares FPGA `B=4` with GPU `B=1`. Run the GPU at `B=4`.

#### AXI review
I found no race or protocol violation in `bridge.sv` or the mux by reading. That is not proof, since the multi-beat paths are untested at `LANES=8`.

### 3.3 Shot 4: IHP SRAM tile

**What holds up**
- **[RAN]** Both macros are used: 256 reads and 128 writes, 64 of them concurrent.
- **[READ]** `0.396 µW` per macro matches the Liberty value exactly (`cell_leakage_power : 396.0310` nW). It is a **library model value**, not a silicon measurement.

**Problems**
1. **The SRAMs are unpowered in the layout.** `pnr_ihp_sram.tcl` never builds a power grid. **[RAN]** `VDD!`, `VDDARRAY!` and `VSS!` on the macro I inspected (bank 0) all report `net=NULL`. The report blames DRCs on "PDN straps" that do not exist. Adding a grid will change area, routing and probably DRC.
2. **134 undisclosed electrical violations [RAN]:** 106 max-capacitance, 24 max-slew, 4 max-fanout. All 106 are SRAM outputs, loaded up to about `0.14 pF` against a `0.064 pF` limit. That is **outside the characterized Liberty tables**, so SRAM delay is extrapolated. The flow never runs `report_check_types`.
3. **4 of the 6 DRCs are shorts**, on `wr_en` and `x_vec[14]`. As drawn, the write-enable net is shorted. "EXACT parity" tests the netlist, not this layout.
4. **Energy per MAC is understated.** `8.38 pJ/MAC` assumes 16 MACs every cycle. The VCD has 256 MAC cycles in 329. Correct for this trace: **`10.77 pJ/MAC`** (+28.5%), still without glitches.
5. **Parity never checks Log4 mode.** **[RAN]** I replaced the Log4 expander with a constant and got the **same hash**, `fffffe5dffffddc4`. Only the final 32 Log8 cycles matter.
6. **Clock model:**
   - `power_typ.log` and `power_slow.log` use an **ideal** clock. The typical-corner summary correctly quotes the propagated `+1.93 ns` from P&R.
   - The published slow-corner figure is ideal. **[RAN]** Propagated, it is **`−5.48 ns`**, about `51.3 MHz`.
   - Clock-tree **power** is still counted.
7. **The slow-corner miss is a real failure at 71.4 MHz.** It is disclosed. `50 MHz` is supportable only after the electrical violations are fixed. The fast corner was not run; **[RAN]** hold passes there at `+0.21 ns`.
8. **Parasitics are global-route estimates**, not extraction from the detailed route.
9. **"Retiring" the 45 nm leakage is invalid.** Leakage at 130 nm says nothing about a 45 nm macro. The `< 0.0001 mJ/token` figure mixes nodes and must go.
10. **The shipped command does not reproduce the ledger.** It defaults to 10 ns; the ledger and testbench use 14 ns.

### 3.4 Tiny Tapeout bring-up script

- **`selftest` works [RAN]:** the RTL returns `(38001, 38976)`.
- **`power_loop` does not.** The RTL accepts exactly 4 activations per start (`tt_um_r1_log8_reuse.sv:47-52`), then drops `active` and forces PE inputs to zero. The script starts once and holds `uio = 0x02` forever.

```
power_loop: 50000 clocks, MAC-active cycles=4, accumulator changes=3
```

- Even if fixed, a MicroPython loop updates pins far slower than 50 MHz, so activity would be far below one new input per clock.
- **Fix:** drive a repeating `start + 4 × issue` pattern from **PIO with DMA**. The maximum MAC duty is 80%. Record idle power separately.
- **The opcode documentation is fictional.** There is no shadow bank, swap or latch. `0x09` reads the load count and `0x08` reads the step count. The sequence works because those are harmless reads.
- Confirm on the actual board that the RP2040 can generate an exact 50 MHz PWM clock. I did not verify this.

---

## 4. SpaceX SEU and edge audit

### 4.1 Injection mechanics

| Check | Result |
|---|---|
| Same bit-error rate per stored bit? | **Yes.** Flips are binomial over `weights × bits` (`seu.py:71-87`). |
| FP8 NaN codes correct? | **Yes**, only `0x7F`/`0xFF`, with no Inf. |
| FP8 scaling fair? | **No.** Every row's peak maps to `0x7E`, **one bit from NaN**. |
| Same flips across formats? | **No.** One random stream is consumed sequentially. "Identical bit-flip seeds" (`...EDGE_BENCH.md:96`) is false. |
| Conv weights hit? | **No**, only the three dense layers. The docstring at `seu.py:325` says otherwise. |
| Same arithmetic at BER 0 and above? | **No.** BER 0 uses quantized activations and the bit-exact kernel; BER > 0 uses float activations and `F.linear` (`seu.py:330-358`). Clean and faulted points are not one curve. |
| Models reproducible? | **No.** Networks are created before `manual_seed(42)`, so initial weights are unseeded. |

### 4.2 The INT8 result is an artifact

**Matrix test [RAN], BER = 1e-2, 120 trials**

| Format | Median error | p99 error | Crashes |
|---|---:|---:|---:|
| INT8 two's complement | 0.607 | 0.714 | 0% |
| **INT8 sign-magnitude** | **0.359** | **0.449** | 0% |
| INT8 two's complement, `g32` | 0.394 | 0.502 | 0% |
| **R2 Log8** | **0.354** | **0.433** | 0% |
| **FP8, decoded as in your own RTL** | **0.358** | **0.425** | **0%** |
| INT4 two's complement `g32` | 0.465 | 0.565 | 0% |
| **INT4 sign-magnitude `g32`** | **0.328** | **0.381** | 0% |
| R2 Log4 `g32` | 0.375 | 0.466 | 0% |

- **The advantage comes from sign-magnitude storage, not logarithms.** INT8 gets it with a trivial storage recoding. INT4 with the same change **beats** Log4.
- Clamping two's-complement INT8 would not help: a flipped MSB still gives a legal code.

**Log8 is worse on sparse weights [RAN]**

| Weights pruned | INT8 median | INT8 sign-mag. | R2 Log8 |
|---:|---:|---:|---:|
| 0% | 0.607 | 0.359 | **0.354** |
| 50% | 0.615 | **0.365** | 0.693 |
| 90% | 0.777 | **0.434** | **1.073** |

- Cause: zero is code `0` and full scale is code `1`. **One flip turns an exact zero into ±1.0 × peak.** Log4 has the same defect.
- The report's explanation is also off. 98% of these Log8 codes have their top magnitude bit clear, so most top-bit flips attenuate the weight. The protection depends on the weight distribution.

**Telemetry [RAN], BER = 1e-2, 6 trained models × 15 trials**

| Format | Raw inputs (as shipped) | Standardized inputs |
|---|---:|---:|
| Clean | 95.6% | 99.0% |
| INT8 | 68.1% | **98.9%** |
| INT8 `g32` | 95.4% | 99.0% |
| INT4 `g32` | 94.7% | 99.0% |
| FP8, own RTL decode | 87.6% | 98.9% |
| **R2 Log8** | 88.1% | **98.9%** |
| R2 Log4 `g32` | 94.7% | 98.9% |

- **Standard input normalization removes the whole gap.** Raw channels have means near 1.0 and 0.5, so weight errors are multiplied by a large constant and push the classifier toward "anomaly".
- On raw inputs, **INT8 with `g32` scales beats Log8**. "Log4 +20 pts over INT8" is a grouping effect: INT4-g32 matches Log4-g32.

### 4.3 The float "crashes" are a missing-guard result

- **FP8:** the benchmark charges FP8 for NaN, while the Shot 2 FP8 RTL has no NaN. With that decode, crashes fall from 63% (BER 1e-3) to **0%**. Pick one FP8 for both studies.
- **BF16/FP16:** a clamp to the stored row peak removes all crashes. Accuracy is then worse than Log8 (0.68 and 0.65 vs 0.35), so R2 keeps a **real but smaller** advantage over 16-bit floats.
- "Crash" means one bad output among 1,024 or error above 5×. It is not a system crash.

### 4.4 Unprotected scales reverse the headline

The report assumes ECC-protected scales. Exposing FP16 scales to the same error rate **[RAN]**:

| Format | Crash at 1e-3 | Crash at 1e-2 |
|---|---:|---:|
| R2 Log8, per-row scale | **14.2%** | **70.0%** |
| R2 Log4, `g32` scales | **50.8%** | **98.3%** |

- INT8 and INT4 with the same scales would face the same exposure. The point is that **"0.0% crashes" depends on the ECC**, which is excluded from the area, energy and storage numbers.
- At BER 1e-2, simple SECDED is itself overwhelmed: a 72-bit word averages 0.7 flips and often has two or more.

### 4.5 The vision model is not usable

- **62.33% on a balanced binary task, with F1 of 49.8%, is a failed model.**
- **[RAN]** Five seeds gave 64–70% **training** accuracy, so it is underfit, not overfit. It finds only **28–48% of hazards**.
- **One hand-written feature** (gradient spread in the centre patch) scores **79.3%**.
- Accuracy rising with radiation (`62.33% → 63.49%` for INT8, `62.67% → 63.67%` for Log4) is noise around a badly placed threshold. It appears in all four integer and log formats. In my five models it does not consistently appear.
- **Remove the vision result entirely.** A landing detector that misses most hazards damages credibility with any aerospace reader.

### 4.6 Radiation realism
- **BER 1e-2 is one flip per 100 bits.** At an illustrative `1e-7` upsets/bit-day, that is about **270 years** without scrubbing. Lead with mission-derived rates.
- Not modelled: multi-bit upsets, activations, accumulators, control logic, instruction memory, latch-up or total dose.
- A p99 from 120 trials is roughly the second-worst sample. No confidence intervals are given.
- Figure 4 pairs `g64` storage with `g32` fault data. Calling this a "SWaP scorecard" is unsupported, as it contains no power or weight measurement.

### 4.7 Fix checklist for the real-NASA re-run

**Data**
- [ ] **HiRISE:** use a public labelled set, such as the JPL HiRISE landmark data. Check its licence and label definitions first.
- [ ] Split by **source observation**, never by crop. Keep augmented copies of an image in one split.
- [ ] Orbital landmark classification is not landing-hazard detection. Name the task honestly.
- [ ] **Telemetry:** use the public NASA SMAP/MSL anomaly data. Split by channel and time.
- [ ] Do not use point-adjusted F1. Report event-level precision and recall, false alarms per day, and a trivial-threshold baseline.
- [ ] Standardize inputs using training statistics only.

**Models**
- [ ] Set a clean-accuracy gate **before** injecting faults: beat a simple baseline and approach a published result.
- [ ] Seed before model construction. Train at least 5 models per task.
- [ ] Report per-class recall, not accuracy alone.

**Formats**
- [ ] Include INT8/INT4 in two's complement **and** sign-magnitude, per-row **and** `g32`.
- [ ] Include FP8 with NaN trap, NaN-to-zero and saturating decode, plus peak headroom away from `0x7E`.
- [ ] Include clamped BF16/FP16.
- [ ] Test R2 with a **safer zero code**, and test pruned weights.
- [ ] Compare at equal grouping and at equal total storage, including ECC bits.

**Faults**
- [ ] Use one arithmetic path at every BER, including 0, with quantized activations.
- [ ] Inject into **all** layers, scales, activations and accumulators. Report each separately.
- [ ] Run three protection cases: none, ECC on scales, ECC on everything. Charge the ECC cost.
- [ ] Use common random numbers across formats where bit positions correspond.
- [ ] Derive BER from orbit, shielding, device cross-section and scrub interval. Add multi-bit upsets.

**Statistics**
- [ ] Use at least 1,000 fault trials per point for tail claims.
- [ ] Bootstrap over **models and faults**, and report 95% intervals.
- [ ] Commit the protocol and pass/fail rule **before** running.

---

## 5. Top five actions, by credibility impact

1. **Correct the SpaceX material before anyone external sees it.** Remove the vision result, the INT8 "+18.2 pts" claim, and "0% crashes" without its ECC condition. Defensible replacement: *"Bounded weight codes avoid the exponent explosions of unguarded BF16/FP16. Sign-magnitude INT8 performs similarly."*

2. **Block the F2 `B=4` build.** Set `KV_CAP=32768`, add the aperture assertion, and check contexts 2 and 3 against golden tokens. Then pass a full `B=4` simulation of the top level. Re-estimate LUTs, URAM and latency.

3. **Repair Shot 2 and re-issue it.** Use SDF-annotated simulation, FP8 without `-booth`, correct step4 codes and per-row `g32` stimulus. Report 3–5 placements per tile, and state the dual-mode Fmax loss. Lead with Log8 vs INT8, which survives.

4. **Withdraw the `g64` claims and run the 7B test on `g32`.** Include INT4, FP4 and NF4 at both group sizes, equal activation scaling and a BF16 + LoRA control. State plainly that INT4 wins on MAC energy and area.

5. **Downgrade Shot 4 and fix the TT power kit.** Call the IHP tile a "routing prototype" until it has a power grid, clean electrical checks, no shorts and extracted parasitics. Correct `8.38` to `10.77 pJ/MAC` and drop the 45 nm leakage inference. Rewrite `power_loop` with PIO/DMA before chips arrive.

**Also urgent:** copy the routed databases and logs out of `/dev/shm` and commit their hashes. A reboot would destroy the evidence behind Shots 2 and 4.

---

## Appendix: limits of this audit

- **Glitch runs** used approximate fixed delays with no wire delay. Trust the direction more than the size.
- **Placement noise** comes from one extra placement each for Log8 and dual. FP8 without `-booth` was routed once.
- **Shot 1 replication** used the same small model and test slice as the original. It says nothing about 7B models.
- **F2 blocker** was shown on the KV module with the shipped parameters, not a full `B=4` top-level run. The fault path to the host was traced by reading.
- **IHP limit counts** are the same at the typical corner alone and with all three corners loaded.
- **NASA dataset notes** and the `1e-7` upset rate are from general knowledge, not checked here.
- Audit scripts and logs are in `/tmp/audit_w/`, which is also volatile.
