# eml-syzygy-sensor (v0.1.0): calibration-free sensor front-end via nuisance-eliminating syzygies

Round-1 build of Product 8. It reuses the repo's GR syzygy method (exact rational nullspaces plus an SVD
cross-check), the native `DagArenaN` EML evaluator, 256-bit Arb ball arithmetic and C99 code generation.
With these it removes unknown nuisance fields (receiver gain drift, B1 error, couplant transmission,
temperature-driven sound speed, remnant mass and distance) **algebraically, before reconstruction**.

Policy: [`../../TRUST_BOUNDARY.md`](../../TRUST_BOUNDARY.md), *evidence first, claims second*. Every number
below is read from `syzygy_sensor_report.json` / `hardware_profile.json`, which `benchmark_syzygy_sensors.py`
writes. **All physics results are on synthetic forward models.** No scanner, specimen or detector data was used.

| Claim | Grade |
| :--- | :--- |
| `∂S/∂ν_j ≡ 0` for every mined syzygy and every modeled nuisance | `SYMBOLIC_EXACT_SYMPY` (CAS `simplify`, **not Lean**) + exact rational term-by-term cancellation |
| Same identities, numerically | `CERTIFIED_ARB_256B` on 64 point balls per nuisance (|enclosure| ≤ 1e-71) and 64 finite-drift pairs `S(θ,ν) − S(θ,ν')` (|enclosure| ≤ 4e-75) |
| Box enclosures over the whole physical box | Arb, **necessary condition only**: adaptive cells (12–303), all finite and all containing 0 |
| C99 rounding error | `CERTIFIED_ARB_256B` per frame, under the standard model with libm `log`/`pow` ≤ 1 ulp (**assumption**) |
| MRI / NDT / GW benchmarks | `SYNTHETIC_FORWARD_MODEL_BENCHMARK` |
| Kerr QNM spectrum | `EMPIRICAL_FIT` (Berti, Cardoso & Will 2006; few-percent accuracy) |

## What the miner does (`syzygy_miner.py`)

Given forward models `y_m(θ, ν)`, it searches for `S = Σ c_m log y_m = log Π y_m^{c_m}` with `∂S/∂ν_j ≡ 0`:

1. **Exact arm.** Each entry `∂ log y_m / ∂ν_j` is split into distinct symbolic basis functions with rational
   coefficients. The constant nullspace of that rational matrix comes from `sympy.Matrix.nullspace()`.
   This is sound, because every returned vector cancels term by term.
2. **Numeric arm.** The same matrix is sampled at 48 box points. Its singular-value gap must reproduce the exact
   nullity (gap ratios ≥ 4e14 here). A brute-force integer-exponent lattice scan over `[-4,4]^M` (6,560 monomials)
   must find only vectors inside the exact nullspace.
3. **Verification.** `sympy.simplify` gives zero. Arb (256-bit) evaluates `Σ c_m (∂y_m/∂ν)/y_m` with numerator and
   denominator as separate balls, so sympy's own `y'/y` cancellation is not trusted.
4. **Log-EML / DagArenaN.** The integer-scaled syzygy `N·S = Σ n_m log y_m` is built as an EML tree
   (`eml.tree_n`). It is evaluated on the native engine and agrees with numpy to ≤ 1.5e-14. It stays constant
   under nuisance drift to ≤ 1.2e-14.
5. **C99 emission.** `eml_syzygy_sensor.h` is header-only and zero-dependency (`<math.h>` only). It has fp64 and
   fp32 kernels with `DOMAIN` / `POLE` / `RANGE` flags and `NAN` outputs on `DOMAIN` or `POLE`.

### Mined syzygies

| Vertical | Nuisances eliminated | Syzygy (nullity) | Calibration |
| :--- | :--- | :--- | :--- |
| Low-field MRI | scan gains `G_a ≠ G_b`, proton density `ρ`, B1 flip scale `b` | `A2·B1 / (A1·B2)` (1) | `R2 = S/(TE_b − TE_a)`, exact (residual 0) |
| Harmonic UT NDT | couplant `γ`, sound speed `c(T)`, attenuation `α0(T)` | `A2 / (A1 · TOF² · A(2f)^½)` (1) | `β = K·S`, `K = 1/(6.25e10 π²)` exact, Arb ball radius 4e-88 |
| GW ringdown | detector-frame mass `M_z`, luminosity distance `D_L` | `(1/τ220)/ω220 = 1/(2Q)` and `ω330/ω220` (2) | Kerr consistency residual `R1 − R1_Kerr(χ̂(Q))` |

The NDT exponents (−1, 1, −2, −½) differ from the textbook relative nonlinearity `A2/A1²`. The miner finds that
with a shared couplant, `A2/A1²` still carries `γ⁻¹`. The half-power fundamental at `2f_a` cancels both `γ` and the
linear-in-`f` attenuation. **No novelty claim** is made for any syzygy (TRUST_BOUNDARY / rule 13). The MRI one is a
variant of the classical multi-echo ratio, and couplant-insensitive nonlinear-UT ratios exist in the literature.
No literature check has been done.

## Results (full run: 50,000 drifting frames per vertical, `gcc 16.2.1 -O2 -std=c99 -Wall -Wextra -Werror -pedantic`)

### C99 differential test

| Kernel | Valid frames | Guard trips (DOMAIN / POLE / RANGE) | Bit-identical vs Python `math` reference | fp64 max err / rigorous bound (Arb) | fp32 max err / bound | ns/frame |
| :--- | :-: | :-: | :-: | :-: | :-: | :-: |
| MRI `R2` | 48,755 | 808 / 437 / 3,335 | 48,755 (0 ulp) | 2.7e-14 / 5.1e-13 s⁻¹ (0 violations / 20k) | 1.2e-5 / 2.8e-4 s⁻¹ | 73 |
| NDT `β` | 49,050 | 819 / 131 / 0 | 49,050 (0 ulp) | 4.0e-15 / 2.5e-14 (rel 4.0e-16) | rel 2.3e-7 / bound 1.3e-5 abs | 14 |
| GW residual | 48,689 | 816 / 60+117 / 318+117 | 50,000, all 4 outputs | 1.2e-15 / 1.3e-14 | n/a | 119 |

Flags agree on all frames between C and the Python reference, for fp64 and fp32. Whole-box a-priori rounding
bounds hold: MRI `|ΔR2| ≤ 2.45e-13 s⁻¹` (fp64) and `≤ 1.3e-4 s⁻¹` (fp32), from an Arb sup of `Σ|log s_m|` over 243
sub-boxes. NDT relative error is `≤ 9.99e-16` (fp64) and `≤ 5.4e-7` (fp32).

### Vertical 1: portable low-field MRI (64 mT), two scans × two echoes

The protocol uses echoes at TE_a, 2TE_a (scan a) and TE_b, 2TE_b (scan b, gain drifted), with TE_a = 20 ms and
TE_b = 60 ms and Rician magnitude noise. SNR is defined on echo A1.

| SNR (dB) | syzygy bias / RMSE | naive within-train (ignores B1) | naive cross-scan (ignores gain drift) | oracle (nuisances known) |
| :-: | :-: | :-: | :-: | :-: |
| 5 | −99% / 280% | −17% / 353% | −52% / 190% | −84% / 95% |
| 10 | −78% / 228% | +17% / 250% | −17% / 154% | −46% / 57% |
| 20 | −16% / 102% | +21% / 81% | 0% / 108% | −8% / 16% |
| 30 | −1.1% / 38% | +21% / 39% | 0% / 98% | −0.9% / 4.5% |
| 40 | −0.06% / 12% | +21% / 32% | 0% / 96% | −0.1% / 1.4% |

- **Nuisance cancellation:** at 40 dB the correlation of the syzygy estimate with `log(G_b/G_a)` is −0.010 and with
  `log κ` is −0.007. The naive cross-scan estimator correlates −0.998 with the gain ratio, and the naive
  within-train estimator −0.94 with `log κ`.
- **Honest cost:** with every nuisance unknown, the 4×4 log-linear model is exactly determined. The syzygy's
  delta-method variance therefore **equals the unknown-nuisance CRLB** (max deviation 4e-13), and no unbiased
  estimator on these 4 channels does better. The resulting variance inflation against a known-gain oracle is
  **≈ 40–120×**: 12% RMSE even at 40 dB. Monte-Carlo MSE/CRLB is 0.98–1.09 at ≥ 30 dB.
- **Protocol design:** a CRLB grid search (TE_a ≥ 10 ms) picks TE_a = 10 ms and TE_b = 50 ms. That improves the
  standard deviation 1.33×. Monte-Carlo at 30 dB (SNR at TE = 0) confirms it: RMSE 52% → 42%.

### Vertical 2: harmonic ultrasonic NDT (aircraft wing / reactor vessel steel)

The setup is 5 MHz plus a 10 MHz second harmonic, with a 10 MHz fundamental, TOF, a 20 mm path,
ΔT ∈ [0, 300] K (`c` and `α0` drift), and fundamental / harmonic SNR of 50 / 30 dB. Healthy specimens have β = 5
and damaged ones β = 6.25 (+25%, early fatigue), each with 3% material scatter.

| Couplant drift | syzygy AUC / FAR@POD90 | conventional `A2/A1²` | raw `A2` | syzygy β median / p99 error |
| :-: | :-: | :-: | :-: | :-: |
| ±0% | 0.9999 / 0.0% | 0.9998 / 0.01% | 0.9999 / 0.0% | 2.2% / 8.4% |
| ±10% | 0.9999 / 0.01% | 0.985 / 4.5% | 0.798 / 55% | 2.2% / 9.2% |
| ±20% | 0.9995 / 0.05% | 0.886 / 32% | 0.670 / 74% | 2.2% / 11% |
| ±40% | **0.990 / 1.3%** | 0.738 / 57% | 0.587 / 84% | 2.1% / 22% |

The remaining loss at ±40% is SNR loss at weak coupling: the harmonic scales as `γ³`. It is not bias, because the
median β error stays at 2.1%.

### Vertical 3: GW ringdown, Kerr vs black-bounce (Simpson–Visser) consistency

- The invariants `Q` and `R1` are unchanged under a 10× sweep of `M_z` (spread 4e-16). `D_L` has zero coefficient.
- The noise-free Kerr residual is ≤ 1.1e-15.
- Black-bounce model: the miner derives symbolically that the static Simpson–Visser light ring keeps
  `Ω_c` (ratio 1) and that `λ²` scales by `1 − b²/(9M²)`. Applied as an **ansatz** to the rotating remnant, damping
  times grow, giving a Q shift of +6.1% at b/M = 1.

| Ringdown SNR | power at 5% FAR, b/M = 0.5 | b/M = 0.75 | b/M = 1.0 |
| :-: | :-: | :-: | :-: |
| 30 / 100 | ≈ 5% (no power) | ≈ 5% | ≈ 5% |
| 300 | 5% | 6% | 10% |
| 1000 | 8% | 28% | 76% |
| 3000 | 47% | 96% | 99.99% |

**Finding:** with only (ω220, τ220, ω330), a pure damping-time deformation is nearly degenerate with spin, because
`ω330/ω220` barely moves with χ. The test only bites at ringdown SNR ≳ 1000. At realistic SNR the power is at or
below the false-alarm rate.

## Honest limitations

- **Noise variance inflation near singular denominators.** The MRI estimate divides by `TE_b − TE_a`. The C kernel
  raises `POLE` below 1 ms, but variance grows as `1/(TE_b − TE_a)²` well before that. The smallest echo (B2,
  2TE_b, two refocusings) dominates: at SNR 25 dB, relative std is 0.6–0.84 for T2 = 40–200 ms. Variance inflation
  against the oracle reaches 116× at T2 = 40 ms. When B2 sinks into the noise (T2 ≲ 30 ms at 25 dB), the estimate
  collapses (bias −37% to −130%). The log-domain kernels have the same structural weakness for any channel near 0,
  which is why `s_floor` is part of the API. The NDT kernel divides by `TOF²·A1·√A(2f)`, and the GW kernel has a
  power pole at `Q → q1`.
- **Rician bias at low SNR (< 10 dB).** Magnitude data have a noise floor of about σ√(π/2), so small echoes read
  high and R2 is underestimated: −78% at 10 dB and −99% at 5 dB. Even the oracle is biased there (−46%, −84%).
  No Rician bias correction is implemented. Do not use the kernel below about 20 dB on A1 without one.
- **Model scope.** These are assumptions, not results:
  - MRI uses first-order refocusing with no stimulated-echo (EPG) pathways.
  - NDT assumes the same couplant on both faces and linear-in-`f` attenuation. Independent transmit/receive
    couplants need one more channel.
  - The eddy-current channel and pulse-echo free-surface harmonic cancellation are **not modeled**.
  - Only nuisances that act log-linearly are eliminated. Additive offsets need a polynomial-dictionary extension
    that has not been built.
- **GW systematics.** The Berti–Cardoso–Will fits are accurate to a few percent, comparable to the b/M ≤ 1 signal
  (≤ 6% in Q). On real data, exact Kerr QNM tables are mandatory. The black-bounce spectrum is a static eikonal
  ansatz, not a computed QNM spectrum of a rotating black bounce. The noise model uses assumed leading-order
  single-mode Fisher scalings (σω/ω = 1/(√2 Q ρ), στ/τ = 2/ρ, ρ330 = 0.25ρ), not Bayesian parameter estimation.
- **Proof strength.** The identities are sympy-simplified and Arb-checked, **not Lean-proved**. Arb box enclosures
  over cells are a necessary condition only. The fp bounds assume libm `log`/`pow` within 1 ulp. Bit-identity holds
  between gcc + glibc and CPython `math` on this machine. Other libms may differ by ulps, and the Arb bound still
  applies.

## Hardware profile and chip thesis (`hardware_profile.json`)

Each number in the file is labelled `derived` (from the models or the measured C kernels) or `assumption`.

- **Low-field MRI.** Larmor frequency 2.725 MHz. Required ADC dynamic range is about 75 dB (≈ 12.2 ENOB), derived
  as 40 dB voxel SNR + 42 dB k-space coherent gain + 6 dB headroom + 10 dB ADC-below-thermal margin − 23 dB
  decimation gain, at an assumed 20 MSPS. The LNA NF ≤ 0.5 dB is an assumption. The kernel takes 73 ns per voxel,
  so a 128×128×32 volume takes about 38 ms on one core.
- **NDT.** The harmonic sits −64 to −45 dB below the fundamental. ADC dynamic range is about 100 dB without a notch
  and about 60 dB (≈ 9.7 ENOB) with a 40 dB fundamental notch. Sampling is 100 MSPS (assumption). TOF resolution
  must be ≤ 16.9 ns for 1% β accuracy.
- **Proposal C** (Mixed-Signal Analog Syzygy Pre-Filter + Digital Interval Guard DSP), verdict from this round:
  - **MRI: not recommended** for the analog log stage. A 2% R2 error needs ≤ 0.017 dB log conformance per
    channel.
  - **NDT: marginal.** It needs ≤ 0.097 dB.
  - Commercial demodulating log amps are typically specified at roughly ±0.1 to ±1 dB. That range is a datasheet
    assumption, not measured here.
  - **Recommended:** high-ENOB ADC, digital log/syzygy kernel and the digital interval-guard DSP. Keep analog only
    for notch filtering and dynamic-range compression.

## Run

```bash
cd ExperimentEML
.venv/bin/python "EML-based Products/eml-syzygy-sensor/benchmark_syzygy_sensors.py"      # ~20 s, writes JSON + header
.venv/bin/python "EML-based Products/eml-syzygy-sensor/benchmark_syzygy_sensors.py" --quick
.venv/bin/python -m pytest -q "EML-based Products/eml-syzygy-sensor/test_syzygy_sensor.py"   # 15 tests
```

| File | Role |
| :--- | :--- |
| `syzygy_miner.py` | models, exact/SVD/lattice mining, sympy + Arb certification, DagArenaN cross-check, Arb running-error backends, C99 emitter |
| `eml_syzygy_sensor.h` | generated ANSI C99 header (fp64 + fp32 kernels, guards) |
| `c/differential_harness.c` | C driver for the differential test and throughput timing |
| `benchmark_syzygy_sensors.py` | drifting-frame generation, C differential test, three vertical benchmarks, hardware profile |
| `syzygy_sensor_report.json`, `hardware_profile.json` | evidence (regenerated on every run) |
| `test_syzygy_sensor.py` | 15 pytest tests: symbolic ∂S/∂ν ≡ 0, Arb certification, gcc `-Werror` bit accuracy, guards, SNR/ROC/power curves |
