# eml-translinear-analog: EML DAG → translinear silicon compiler + nonlinear MNA solver

This package compiles a shared EML circuit (`CompiledDagN` / `DagArenaN`, single operator
`eml(a,b) = exp(a) − ln(b)`) into an analog **translinear SPICE netlist** (one `EML_TL_CELL`
per gate). It then solves that netlist with a **device-level nonlinear Modified Nodal Analysis
(MNA) Newton–Raphson solver** and runs an honest **ADC/DAC crossover kill-test** against 28 nm
and 7 nm digital CMOS.

**Short answer:** compiling one cell per EML gate does not beat digital on any of the four
real workloads, at any resolution, untrimmed or with large trimmed devices. The energy-only
crossover appears near 15–16 b, where the ADC thermal wall bites, but measured analog
ENOB is ≤ 7 b. The physics
explains why: offset/U_T and I_S-mismatch errors, cancellation inside `exp(a) − ln(b)`, and
dynamic range. Analog only competes in shallow, real-domain, low-resolution sensor
front-ends. The strongest physical result is the **Gate-0 domain scan**. The literal EML
lowering of the FitzHugh–Nagumo step routes 8 gates through `b ≤ 0` or complex values on
every sample. So no positive-current translinear circuit exists for it.

## Epistemic grades ([`../../TRUST_BOUNDARY.md`](../../TRUST_BOUNDARY.md): evidence first, claims second)

| Grade | What it covers | What is *not* claimed |
| :-- | :-- | :-- |
| `ANALYTICAL_DEVICE_MNA_SIMULATION` | DC operating points from `mna_engine.py`. Models: Ebers–Moll transport + Early effect (Gummel–Poon q_b), finite β_F/β_R, emitter resistance R_E (internal node), I_S(T) with XTI/EG, SPICE area scaling; simplified EKV NMOS (constant slope n, V_T0(T)); op-amp macro (finite A0, offset, tanh output clipping). | Not a foundry PDK. No transient or AC analysis. No layout parasitics. **No tape-out and no silicon measurement.** ngspice/Spectre are not installed, so the netlists are not cross-checked against a commercial simulator. |
| `CERTIFIED_ARB_256B` | Ideal EML reference values: 256-bit `python-flint` Arb balls with Gate-0 cut-exact phase tracking (values kept as `r + kπi`). Reported ball radii ≤ 1e-69. | A reference at the sampled points only. |
| `ANALYTICAL_HARDWARE_MODEL` | Shot/thermal/op-amp noise (linear adjoint propagation), bandwidth and settling latency, power and energy, ADC/DAC energy, digital energy per gate. | The digital energy per EML gate is an **assumed table**, not a synthesis result. |

## Files

| File | Purpose |
| :-- | :-- |
| `translinear_compiler.py` | DAG import (`CompiledDagN`, `TreeN`, native Rust Gödel `DagArenaN` round trip). Range analysis and static gain staging. Gate-0 guard. `emit_spice_netlist(dag, name)`. Levelized batched `simulate_translinear_mna`. Global `simulate_netlist`. Arb reference. Noise, energy, ADC and digital models. The 4 workloads and the depth cascades. |
| `mna_engine.py` | Batched MNA Newton–Raphson with SPICE `pnjlim` junction limiting, an op-amp input limiter, op-amp gain continuation and GMIN stepping, sub-batch fallback, and dense or sparse LU. SPICE parser/flattener for `.SUBCKT`/`X`/`.MODEL`/`PARAMS:`/`{expr}`. |
| `benchmark_translinear.py` | Full benchmark. Writes `translinear_report.json`, `hardware_profile.json` and `netlists/*.cir`. |
| `test_translinear_analog.py` | 14 pytest checks (see the Tests section). |
| `netlists/*.cir` | Emitted SPICE netlists for the realizable-domain compiles. |

```bash
.venv/bin/python "EML-based Products/eml-translinear-analog/benchmark_translinear.py"          # ~5-10 min
.venv/bin/python "EML-based Products/eml-translinear-analog/benchmark_translinear.py" --fast   # ~1 min
.venv/bin/python -m pytest "EML-based Products/eml-translinear-analog/test_translinear_analog.py" -v
```

## The cell (`EML_TL_CELL`, BiCMOS/SiGe HBT, ±1.65 V)

```
 V_a ─RA1─┬─[OA1 inv. atten. k=RA2/RA1]─ o1 = −k·V_a ──B Q2(ref)  I_ref2=I_U/s_e → nc2 ─[OA2]→ ne (common emitter)
          RA2                                         Q1: B=0, E=ne, C=n4   ⇒  I_C1 = I_ref2·exp(k·V_a/U_T)   (exp branch)
 V_b ─RIN─ n3 ◄─ I_guard (Gate-0 clamp, I_b > I_min > 0)
           Q3: C=n3, B=b3 ◄─[OA3]   Q4(ref): C=nc4 ◄ I_ref4, B=0, E=nl ◄─[OA5]   ⇒  V_b3 = U_T·ln(I_b/I_ref4)  (log branch)
 KCL junction n4:   I_out = I_C1 − V_b3/RL    (summed at one wire, zero clock cycles)
 OA4 TIA:           V_out = RF·I_out = v_out·V_U/s_out
```

* **Value encoding.** A wire carries the ratiometric voltage `v·V_U(T)/s_w`, with `V_U = I_U·R_unit`.
  `I_U` is a PTAT unit current, so `V_U/U_T` is constant to first order: this is the
  **temperature compensation**. The residual imperfection is 50 ppm/K. The uncompensated
  option holds `I_U` constant (bandgap).
* **Static gain staging.** A range analysis over the input set picks a per-wire `s_w` (swing
  ≤ 1.2 V), a per-cell exp-current scale `s_e` and a log-input scale `s_bI` (branch currents
  ≤ 200 µA). All of these are just resistor ratios and reference currents.
* **Gate-0 guard.** The guard adds `I_guard = 10⁻⁶·I_U` to the log input. A gate whose `b ≤ 0`
  or complex on the input set is flagged statically, and `*@GUARD XGn DOMAIN_GUARD_TRIPPED`
  is written into the netlist. At run time, OA3 saturation or `I_b ≤ I_guard` is counted as a
  dynamic trip. Outputs stay bounded; nothing is silently "fixed".
* **Shared vs unshared.** Op-amp outputs fan out for free, so the shared DAG needs
  `dag_size` cells. The unshared tree needs `tree_size` cells, each with independent mismatch.
* **Netlist.** The netlist is standard SPICE: `.MODEL QNPN NPN(IS BF BR VAF RE CJE CJC XTI EG)`,
  BJT area factors carry I_S mismatch, and the op-amp is the `.SUBCKT OPAMP` behavioural
  B-source `V={VSAT}*tanh({A0}*(V(inp)-V(inn)+{VOS})/{VSAT})` with an IQ supply current. There
  are `.TEMP`, `.OP`, rails `VCC/VEE` and ratiometric input sources. In the EKV variant,
  V_T mismatch is a series gate source `VDTk`.

## Solver validation (MNA vs Arb)

* **Near-ideal devices** (A0 = β = V_A = 10⁹, R_E = 0): the 14-cell LSE netlist matches the
  60-digit `mpmath` and Arb references to < 2·10⁻⁴ relative. A single cell matches to 2·10⁻⁸.
  The error-budget chain matches to 1.3·10⁻⁸ rms.
* **Global netlist vs levelized solve.** The emitted `.cir` is parsed, flattened and solved as
  one sparse MNA system, then compared with the levelized batched per-cell solve. They agree
  to < 10⁻⁷. They should: every cell output is an op-amp output, so loading does not feed back.
* **Transdiode check.** A transdiode log amplifier reproduces `−U_T ln(I/I_S)` over 5 decades
  (1 nA–100 µA).

## Measured results (`translinear_report.json`, `ANALYTICAL_DEVICE_MNA_SIMULATION`)

### Error budget: `log_chain` d = 3, rms error in value units, one factor at a time

| Source | rms error |
| :-- | --: |
| ideal devices (solver floor) | 1.3e-8 |
| nominal systematic (β=200, V_A=80 V, R_E=2 Ω, A0=10⁵), 25 °C | 3.1e-3 |
| R_E = 40 Ω (log conformity) | 1.2e-2 |
| A0 = 10³ | 1.6e-2 |
| **85 °C, PTAT-compensated** | **2.4e-3** |
| **85 °C, uncompensated U_T** | **0.41** (≈170× worse) |
| I_S mismatch 0.5 % (Monte Carlo) | 1.7e-2 |
| op-amp offset σ = 0.2 mV | 2.3e-2 |
| resistor mismatch 0.1 % | 4.5e-3 |
| integrated noise at 10-bit settling | 3.7e-3 |

Offsets and I_S mismatch dominate, and they enter as **σ_Vos/U_T ≈ 0.8 %** per op-amp. This
is intrinsic to log-domain cells: the error is referred to U_T = 25.9 mV, not to the signal
swing. **Pelgrom check:** fitting the I_S-only error against emitter area (1–64) gives a
log-log slope of **−0.53** (ideal −0.5).

### Cascade depth d = 1..6 (worst ENOB over 25/85 °C, 24-trial Monte Carlo + noise)

| d | log_chain untrimmed | auto-zeroed | precision* | exp_chain untrimmed | auto-zeroed | precision* |
| -: | -: | -: | -: | -: | -: | -: |
| 1 | 4.6 | 5.2 | 6.8 | 3.2 | 3.9 | 5.3 |
| 2 | 4.6 | 5.3 | 7.0 | 2.2 | 3.0 | 4.0 |
| 3 | 4.3 | 4.9 | 6.6 | 1.3 | 1.8 | 3.0 |
| 4 | 4.7 | 4.9 | 6.8 | 0.5 | 1.1 | 2.3 |
| 5 | 4.1 | 5.0 | 6.6 | −0.2 | 0.5 | 1.5 |
| 6 | 4.4 | 5.1 | 6.8 | −1.7 | −0.2 | 0.7 |

\*The precision scenario assumes large-area HBTs (σ_IS = 0.1 %), auto-zeroed op-amps
(σ_Vos = 5 µV) and laser-trimmed thin-film resistors (σ_R = 0.02 %).

* **b-port chains (`w_k = eml(x_k, w_{k−1})`)** hold their ENOB with depth, because the
  `−1/b` derivative attenuates upstream errors.
* **a-port chains** lose about **1 bit per stage**: the `e^a` gain amplifies errors, and
  `e^a − ln b` cancels two large terms.
* **`exp_tower` (exp(exp(…)))** reaches max |v| = 7.4·10⁵ at d = 3 (ENOB ≈ 1). At d = 4 it
  overflows float64, so no analog range exists for it.
* **PTAT compensation** improves the 85 °C error 80–400× over uncompensated U_T at every depth.

### Technology: BiCMOS/SiGe vs subthreshold EKV (log_chain, untrimmed, 25 °C)

At depths 1–6, BiCMOS reaches 4.3–4.8 b and EKV 2.4–2.9 b. EKV uses about half the energy
(7.3e-11 vs 1.5e-10 J/eval at d = 1). The EKV threshold mismatch
(σ_VT = 4 mV·µm/√(WL) → σ_I/I ≈ 3 %) and the slope factor n cost it about 2 bits.

### The four EML workloads

| Workload | Shared cells (unshared) | Depth | Realizable samples | Internal current range | Nominal 25 °C rms (PTAT) | 85 °C rms, PTAT / uncompensated | ENOB untrimmed / auto-zeroed / precision | Power, latency @10 b |
| :-- | :-- | -: | :-: | -: | -: | :-: | :-: | :-: |
| `sm_partition_lse`: ln(eˣ+eʸ) | 14 (14) | 12 | 10/12 | 64 dB | 1.2e-3 | 6.1e-4 / 0.108 | 1.7 / 3.1 / 4.0 | 8.8 mW, 2.4 µs |
| `bio_hill_switch`: 1/(1+(K/S)ⁿ) | 127 (513) | 67 | 8/12 | 88 dB | 1.4e-3 | 1.4e-3 / 0.041 | −0.3 / 0.0 / 1.0 | 94 mW, 21 µs |
| `bio_fitzhugh_nagumo`: RK2 step | 942 (1.4·10⁸) | 297 | **0/8** | — | — | — | not realizable | — |
| `sensor_ratio_frontend`: x/y | 86 (299) | 39 | 6/12 | 76 dB | 8.6e-3 | 8.7e-3 / 0.555 | −2.3 / −1.8 / 0.7 | 62 mW, 9.9 µs |

* The ENOBs are worst-case over 25 °C and 85 °C, from 12 Monte Carlo trials plus integrated
  noise, against the 256-bit Arb reference.
* **Shared vs unshared:** for Hill, the unshared tree uses 4.2× the power
  (0.39 W vs 0.094 W) with ENOB 0.03 vs −0.34. For the ratio front-end it uses 3.5× the power
  (0.22 W vs 0.062 W), with ENOB −1.6 vs −2.2. Unshared trees have independent mismatch that
  partly averages, but the cost is 3–4× the energy. The 1.4·10⁸-cell unshared FitzHugh–Nagumo
  tree was not simulated.
* **Global netlist solves:** LSE (276 unknowns), Hill (2,425) and ratio (1,644) all converge
  as single sparse MNA systems, and match the levelized solve to ≤ 3.5·10⁻⁹.
* **Ratio front-end:** the "x/y" lowering routes through 86 EML gates at depth 39, where a
  native log-ratio translinear circuit needs about two cells. A literal single-operator lowering
  makes a depth and dynamic-range explosion out of a one-op workload.

### Gate-0 domain scan (core physical result)

| Workload | Box (4,000 samples) | Realizable fraction | Gates always / sometimes / never tripped |
| :-- | :-- | -: | :-: |
| `sm_partition_lse` | x, y ∈ [−3, 3] | 0.663 | 0 / 4 / 10 |
| `bio_hill_switch` | S, K ∈ [0.05, 20], n ∈ [0.5, 6] | 0.319 | 0 / 30 / 97 |
| **`bio_fitzhugh_nagumo`** | v ∈ [−2, 2], w ∈ [−1, 2], I, ε, a, b, dt in physiological ranges | **0.000** | **8** / 97 / 837 |
| `sensor_ratio_frontend` | x, y ∈ [0.05, 20] | 0.499 | 0 / 18 / 68 |

"Always tripped" gates have a log argument that is ≤ 0 or complex on every sample. The real
compiled lowering needs these sheet-crossing gadgets. Examples are `ln(e − e^y)` inside LSE,
which is valid only for y < 1, and the negative-log subtraction and cube gadgets inside
FitzHugh–Nagumo. **A physical positive-current translinear circuit for the FitzHugh–Nagumo
step does not exist on the scanned box.** The compiler reports this as
`DOMAIN_GUARD_TRIPPED` and does not clamp it silently.

### ADC/DAC crossover kill-test (`ANALYTICAL_HARDWARE_MODEL`)

* **ADC model:** `E_ADC = max(5 fJ·2^ENOB, Schreier 180 dB thermal bound)`. The DAC is
  0.5·E_ADC.
* **Digital model:** `E_gate(b) = E16·(b/16)² + floor`, with E16 = 1.6 pJ (28 nm) or
  0.30 pJ (7 nm) per exp+ln+sub. A digital native op costs 0.5·E_gate.
* **Analog model:** cell power × critical-path settling time for b bits, plus one output ADC
  (sensor-native), plus input DACs (digital I/O).
* **Feasibility:** the analog side counts as feasible only when its measured worst-case ENOB
  ≥ b.

**Result: under this model there is no ENOB/depth corner where literal EML-gate translinear
silicon beats 28 nm or 7 nm digital, either sensor-native or with digital I/O.**
`hardware_profile.json` has `analog_beats_digital_somewhere: false`.

* **Energy gap at 4–8 b.** On the cascades, analog/digital(7 nm) energy is **47× at best**
  and 3,890× at worst. A depth-1 log cell costs 68 pJ/eval at 4 b, against 0.17 pJ for two
  4-bit ADCs plus one 7 nm gate. Five biased op-amps (20 µA each, 3.3 V) times the settling
  latency dominate; the analog ADC savings are only fJ–pJ.
* **The ADC-wall crossover exists, but analog cannot reach it.** At **15–16 b** the input ADCs
  sit on the thermal (Schreier) bound, and analog becomes cheaper. At 16 b, d = 1 costs
  3.4 nJ analog vs 6.4 nJ digital (7 nm); at d = 6 it is 11.6 vs 22.5 nJ. But the measured
  analog ENOB is ≤ 7.0 b even in the large-area trimmed case. The crossover lies **9+ bits
  above** what the silicon can deliver.
* **The kill-test answer.** Pure analog is precision-limited (U_T-referred offsets and
  mismatch; ~1 b lost per exponential stage) long before ADC/DAC energy matters. Multi-depth
  `exp(exp(·))` reaches 7.4·10⁵ dynamic range at d = 3 and overflows at d = 4.

## Verdict for Round 1 (`hardware_profile.json`)

**Do not tape out a literal EML-gate translinear array.**

**Proposal A** (BiCMOS/SiGe log-domain translinear front-end) survives only in one form: an
**op-amp-free, current-mode** log-domain cell for **≤ 6 b, depth ≤ 2, real positive-domain
sensor ratios**. It would need about **47× lower energy per cell** than this voltage-mode cell
to break even, and a digital or interval verifier behind it.

The profile carries:
* the data-driven thesis;
* the Gate-0 domain-scan core results;
* a routing table:
  * digital for ENOB ≥ 8, depth ≥ 3, or any Gate-0 trip;
  * no analog option for exp towers;
* the energy-gap and energy-only crossover tables;
* executable Round-2 audit hooks (test names) for cross-family falsification.

## Tests (`test_translinear_analog.py`, 14 tests)

1. Shockley transdiode over 5 decades.
2. KCL check.
3. SPICE syntax and node connectivity: no dangling nodes, 4 HBT and 5 op-amp devices per cell.
4. Global `.cir` MNA equals the levelized solver and Arb.
5. EKV netlist round trip.
6. MNA converges to the Arb and 60-digit `mpmath` references.
7. Single-cell nominal accuracy within 1 %.
8. PTAT beats uncompensated U_T by more than 10× at 250, 358 and 360 K.
9. Pelgrom 1/√area scaling.
10. Gate-0 negative-argument clamp trips statically, in the netlist and dynamically.
11. ADC/DAC energy crossover logic.
12. Gödel `DagArenaN` round trip and the unshared tree.
13. exp-tower dynamic-range kill.
14. FitzHugh–Nagumo Gate-0 domain scan is structurally unrealizable.

## Limitations

* DC operating points only. Latency and settling come from an analytic single-pole model,
  not transient simulation.
* Noise is linearized: per-cell bandwidth with adjoint propagation.
* Op-amps are behavioural macros with ideal output impedance. Cell-to-cell loading is
  therefore exactly zero, which is what makes the levelized solve exact.
* The digital energy table and the ADC FoMs are assumptions, cited as typical
  state-of-the-art figures. They are not measurements.
* The EKV variant reuses the voltage-mode op-amp cell. A pure current-mode subthreshold cell
  is not modelled.

### Round 2 operating limits

Calibration rejects designs that would require transistor reference or signal currents below the leakage floor. Levelized MNA checks the solved branch currents, op-amp swing, input range, domain guards and Newton convergence before awarding a worst-corner ENOB. The default leakage and compliance limits are 1 pA and 10 mA. A failed solve can return its last iterate for diagnostics. The current envelope is a validity check, not a transistor breakdown model. The regenerated report and hardware profile use the fast benchmark. SPICE deck verification uses the project's parser and DC solver.
